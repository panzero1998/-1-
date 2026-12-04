"""Этапы сбора данных.

Этап A — обход sitemap: URL'ы -> url_frontier (+ url_discovery).
Этап B — разделы каталога и пагинация: товары, которых нет в sitemap.
Этап C — извлечение карточек параллельными пулами по домену.

Правила: каждый URL получает терминальный статус; 404/410 — перманентный
результат (ретраи не делаем); мягкий дедлайн останавливает прогон мягко.
"""
from __future__ import annotations

import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlencode, urlsplit

from .config import DomainConfig, Settings
from .extract import extract
from .http_client import HttpClient
from .sitemap import collect_sitemap_urls
from .status import progress_next_action
from .util import normalize_url, path_depth, url_hash, utcnow

MAX_CATEGORY_PAGES = 400

# Одна SQLite-коннекция используется из нескольких потоков. Python-sqlite3
# сериализует вызовы, но ТРАНЗАКЦИЯ общая: commit() другого потока закрывает
# чужую транзакцию -> "cannot commit - no transaction is active". Поэтому все
# блоки записи (execute + commit) выполняются под этим локом.
DB_WRITE_LOCK = threading.RLock()


# --------------------------------------------------------------------------- служебное

def ensure_domain(conn: sqlite3.Connection, dc: DomainConfig) -> None:
    initial_action = progress_next_action("stage_a", dc.notes, dc.channel)
    conn.execute(
        """INSERT INTO domains(domain, base_url, status, last_crawl, notes)
           VALUES(?,?,?,?,?)
           ON CONFLICT(domain) DO UPDATE SET base_url=excluded.base_url""",
        (dc.domain, dc.base_url, dc.status, utcnow(), dc.notes),
    )
    conn.execute(
        """INSERT OR IGNORE INTO crawl_progress(domain, discovered, verified, extracted,
           duplicates, errors, queue_remaining, last_update, next_action)
           VALUES(?,0,0,0,0,0,0,?,?)""",
        (dc.domain, utcnow(), initial_action),
    )
    conn.commit()


def log_error(conn: sqlite3.Connection, domain: str, url: str, stage: str,
              error_type: str, message: str, http_status: int | None = None) -> None:
    conn.execute(
        """INSERT INTO crawl_errors(domain, url, stage, error_type, message, http_status, occurred_at)
           VALUES(?,?,?,?,?,?,?)""",
        (domain, url, stage, error_type, (message or "")[:500], http_status, utcnow()),
    )


def refresh_progress(conn: sqlite3.Connection, dc: DomainConfig, next_action: str = "") -> dict:
    row = conn.execute(
        """SELECT
             (SELECT COUNT(*) FROM url_frontier WHERE domain=?) AS discovered,
             (SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='extracted') AS extracted,
             (SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='duplicate') AS duplicates,
             (SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='error') AS errors,
             (SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='checked_nonproduct') AS nonproduct,
             (SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='discovered') AS queue_remaining
           """,
        (dc.domain,) * 6,
    ).fetchone()
    data = dict(row)
    data["verified"] = data["extracted"] + data["nonproduct"]
    effective_action = progress_next_action(next_action, dc.notes, dc.channel)
    conn.execute(
        """INSERT INTO crawl_progress(domain, discovered, verified, extracted, duplicates, errors,
           queue_remaining, last_update, next_action)
           VALUES(?,?,?,?,?,?,?,?,?)
           ON CONFLICT(domain) DO UPDATE SET discovered=excluded.discovered,
             verified=excluded.verified, extracted=excluded.extracted,
             duplicates=excluded.duplicates, errors=excluded.errors,
             queue_remaining=excluded.queue_remaining, last_update=excluded.last_update,
             next_action=excluded.next_action""",
        (dc.domain, data["discovered"], data["verified"], data["extracted"], data["duplicates"],
         data["errors"], data["queue_remaining"], utcnow(), effective_action),
    )
    conn.commit()
    return data


# --------------------------------------------------------------------------- Этап A

def stage_a(conn: sqlite3.Connection, dc: DomainConfig, http: HttpClient) -> dict:
    """Обход sitemap домена."""
    ensure_domain(conn, dc)
    robots = http.get(f"{dc.base_url}/robots.txt", dc.domain)
    robots_txt = robots.text if robots.ok and robots.text else None
    conn.execute("UPDATE domains SET robots_txt=? WHERE domain=?", (robots_txt, dc.domain))

    pairs, used, errors = collect_sitemap_urls(http, dc.sitemap, dc.domain)
    conn.execute("UPDATE domains SET sitemap_index=? WHERE domain=?",
                 ("; ".join(used[:50]), dc.domain))

    now = utcnow()
    added = 0
    products = 0
    for url, sitemap_url in pairs:
        if not url.startswith("http"):
            continue
        is_product = dc.is_product_url(url)
        if is_product:
            products += 1
        cur = conn.execute(
            """INSERT OR IGNORE INTO url_frontier
               (domain, url, url_hash, status, priority, source, created_at, updated_at)
               VALUES(?,?,?,'discovered',?,?,?,?)""",
            (dc.domain, url, url_hash(url), 3 if is_product else 5, "sitemap", now, now),
        )
        added += cur.rowcount or 0
        conn.execute(
            """INSERT OR IGNORE INTO url_discovery(domain, url, source, sitemap_url, discovered_at)
               VALUES(?,?,?,?,?)""",
            (dc.domain, url, "sitemap", sitemap_url, now),
        )
    for message in errors:
        log_error(conn, dc.domain, "-", "stage_a", "sitemap", message)
    conn.commit()
    stats = refresh_progress(conn, dc, "stage_b")
    stats.update({"sitemap_urls": len(pairs), "added": added, "product_urls": products})
    return stats


# --------------------------------------------------------------------------- Этап B

def _is_category_like(url: str, dc: DomainConfig) -> bool:
    if dc.is_product_url(url):
        return False
    depth = path_depth(url)
    if depth == 0 or depth > 3:
        return False
    if url.rstrip("/").split("/")[-1].isdigit():
        return False
    return True


def stage_b(conn: sqlite3.Connection, dc: DomainConfig, http: HttpClient,
            max_seconds: int = 240) -> dict:
    """Разделы каталога + пагинация: добираем товары, которых нет в sitemap."""
    ensure_domain(conn, dc)
    started = time.time()
    seeds = list(dc.category_seeds)
    if not seeds:
        rows = conn.execute(
            """SELECT url FROM url_frontier
               WHERE domain=? AND priority=5 AND status='discovered'
               ORDER BY id LIMIT ?""",
            (dc.domain, MAX_CATEGORY_PAGES),
        ).fetchall()
        seeds = [r["url"] for r in rows]

    pagination = dc.pagination or {}
    param = pagination.get("param")
    max_pages = int(pagination.get("max_pages", 0))

    queue = list(seeds)
    seen_cats: set[str] = set()
    added = 0
    pages = 0
    while queue and pages < MAX_CATEGORY_PAGES:
        if time.time() - started > max_seconds:
            break
        url = queue.pop(0)
        norm = normalize_url(url)
        if norm in seen_cats:
            continue
        seen_cats.add(norm)
        pages += 1
        res = http.get(url, dc.domain)
        if not res.ok or not res.text:
            log_error(conn, dc.domain, url, "stage_b", f"http_{res.status}", res.error or "")
            continue
        conn.execute(
            """INSERT OR IGNORE INTO categories(domain, url, name, level, path, source)
               VALUES(?,?,?,?,?,?)""",
            (dc.domain, norm, url.rstrip("/").split("/")[-1], path_depth(url), norm, "category_page"),
        )
        soup_links = _extract_links(res.text, dc.base_url)
        for link in soup_links:
            if dc.is_product_url(link):
                cur = conn.execute(
                    """INSERT OR IGNORE INTO url_frontier
                       (domain, url, url_hash, status, priority, source, created_at, updated_at)
                       VALUES(?,?,?,'discovered',3,'category_page',?,?)""",
                    (dc.domain, link, url_hash(link), utcnow(), utcnow()),
                )
                added += cur.rowcount or 0
                conn.execute(
                    """INSERT OR IGNORE INTO url_discovery(domain, url, source, sitemap_url, discovered_at)
                       VALUES(?,?,'category_page',?,?)""",
                    (dc.domain, link, url, utcnow()),
                )
            elif _is_category_like(link, dc) and normalize_url(link) not in seen_cats:
                queue.append(link)
        # пагинация
        if param and max_pages:
            base = res.final_url or url
            for page in range(2, max_pages + 1):
                if time.time() - started > max_seconds:
                    break
                page_url = f"{base}?{urlencode({param: page})}"
                page_res = http.get(page_url, dc.domain)
                if not page_res.ok or not page_res.text:
                    break
                found = 0
                for link in _extract_links(page_res.text, dc.base_url):
                    if dc.is_product_url(link):
                        cur = conn.execute(
                            """INSERT OR IGNORE INTO url_frontier
                               (domain, url, url_hash, status, priority, source, created_at, updated_at)
                               VALUES(?,?,?,'discovered',3,'category_page',?,?)""",
                            (dc.domain, link, url_hash(link), utcnow(), utcnow()),
                        )
                        added += cur.rowcount or 0
                        found += 1
                if found == 0:
                    break
    conn.commit()
    stats = refresh_progress(conn, dc, "stage_c")
    stats.update({"category_pages": pages, "added": added})
    return stats


def _extract_links(html: str, base_url: str) -> list[str]:
    """Достаёт абсолютные ссылки со страницы (без тяжёлых зависимостей)."""
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin

    soup = BeautifulSoup(html, "html.parser")
    out: list[str] = []
    seen: set[str] = set()
    for tag in soup.find_all(["a", "link"]):
        href = tag.get("href")
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        absolute = urljoin(base_url + "/", href)
        if not absolute.startswith("http"):
            continue
        absolute = absolute.split("#", 1)[0]
        if absolute in seen:
            continue
        seen.add(absolute)
        out.append(absolute)
    return out


# --------------------------------------------------------------------------- Этап C

def _save_product(conn: sqlite3.Connection, dc: DomainConfig, url: str, ex, http_status: int,
                  final_url: str | None) -> str:
    """Сохраняет карточку в products + product_attributes. Возвращает статус."""
    norm = normalize_url(url)
    import json as _json

    conn.execute(
        """INSERT OR IGNORE INTO products
           (domain, url, canonical_url, title, brand, manufacturer_article, seller_article,
            model, barcode, category, subcategory, category_path, price, currency, availability,
            region, http_status, final_url, page_type, source, checked_at, attributes_json,
            description, image_url)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (dc.domain, norm, ex.canonical_url, ex.title, ex.brand, ex.manufacturer_article,
         ex.seller_article, ex.model, ex.barcode, ex.category, ex.subcategory, ex.category_path,
         ex.price, ex.currency, ex.availability, "RU", http_status, final_url, ex.page_type,
         ex.source, utcnow(), _json.dumps(ex.attributes, ensure_ascii=False),
         ex.description, ex.image_url),
    )
    row = conn.execute("SELECT id FROM products WHERE url=?", (norm,)).fetchone()
    if row is None:
        return "error"
    pid = row["id"]
    for name, value in ex.attributes.items():
        conn.execute(
            """INSERT OR IGNORE INTO product_attributes
               (product_id, domain, url, attr_name, attr_value, attr_group)
               VALUES(?,?,?,?,?,?)""",
            (pid, dc.domain, norm, name, value, ex.source),
        )
    return "extracted"


def stage_c(conn: sqlite3.Connection, dc: DomainConfig, http: HttpClient,
            limit: int = 1000, max_seconds: int = 780, workers: int = 4) -> dict:
    """Извлечение карточек из очереди домена."""
    ensure_domain(conn, dc)
    started = time.time()
    rows = conn.execute(
        """SELECT id, url FROM url_frontier
           WHERE domain=? AND status='discovered'
           ORDER BY priority ASC, id ASC LIMIT ?""",
        (dc.domain, limit),
    ).fetchall()
    if not rows:
        return refresh_progress(conn, dc, "done")

    stats = {"fetched": 0, "extracted": 0, "nonproduct": 0, "errors": 0, "duplicates": 0}
    lock_limit = max(1, workers)

    def worker(row):
        url = row["url"]
        res = http.get(url, dc.domain)
        status = res.status
        if status in (404, 410):
            with DB_WRITE_LOCK:
                conn.execute(
                    """UPDATE url_frontier SET status='error', attempts=attempts+1, last_checked=?,
                       http_status=?, final_url=?, page_type='error', updated_at=? WHERE id=?""",
                    (utcnow(), status, res.final_url, utcnow(), row["id"]))
                log_error(conn, dc.domain, url, "fetch", f"http_{status}", "permanent not found", status)
                conn.execute(
                    """INSERT INTO url_checks(domain, url, checked_at, http_status, final_url,
                       page_type, is_product, is_category, is_error, notes)
                       VALUES(?,?,?,?,?,'error',0,0,1,?)""",
                    (dc.domain, url, utcnow(), status, res.final_url, f"http_{status}"))
                conn.commit()
            return "errors"

        if not res.ok or res.text is None:
            with DB_WRITE_LOCK:
                conn.execute(
                    """UPDATE url_frontier SET status='error', attempts=attempts+1, last_checked=?,
                       http_status=?, final_url=?, page_type='error', updated_at=? WHERE id=?""",
                    (utcnow(), status, res.final_url, utcnow(), row["id"]))
                log_error(conn, dc.domain, url, "fetch", "network", res.error or f"http_{status}", status)
                conn.execute(
                    """INSERT INTO url_checks(domain, url, checked_at, http_status, final_url,
                       page_type, is_product, is_category, is_error, notes)
                       VALUES(?,?,?,?,?,'error',0,0,1,?)""",
                    (dc.domain, url, utcnow(), status, res.final_url, res.error or f"http_{status}"))
                conn.commit()
            return "errors"

        ex = extract(res.text, url, dc, min_price=getattr(http, "min_price", 10.0))
        with DB_WRITE_LOCK:
            if ex.is_product:
                norm = normalize_url(url)
                exists = conn.execute("SELECT id FROM products WHERE url=?", (norm,)).fetchone()
                if exists is not None:
                    conn.execute(
                        """UPDATE url_frontier SET status='duplicate', attempts=attempts+1,
                           last_checked=?, http_status=?, final_url=?, page_type='duplicate',
                           updated_at=? WHERE id=?""",
                        (utcnow(), status, res.final_url, utcnow(), row["id"]))
                    conn.commit()
                    return "duplicates"
                _save_product(conn, dc, url, ex, status, res.final_url)
                conn.execute(
                    """UPDATE url_frontier SET status='extracted', attempts=attempts+1, last_checked=?,
                       http_status=?, final_url=?, page_type='product', updated_at=? WHERE id=?""",
                    (utcnow(), status, res.final_url, utcnow(), row["id"]))
                conn.execute(
                    """INSERT INTO url_checks(domain, url, checked_at, http_status, final_url,
                       page_type, is_product, is_category, is_error, notes)
                       VALUES(?,?,?,?,?,'product',1,0,0,?)""",
                    (dc.domain, url, utcnow(), status, res.final_url, ex.notes))
                conn.commit()
                return "extracted"

            conn.execute(
                """UPDATE url_frontier SET status='checked_nonproduct', attempts=attempts+1,
                   last_checked=?, http_status=?, final_url=?, page_type=?, updated_at=? WHERE id=?""",
                (utcnow(), status, res.final_url, ex.page_type, utcnow(), row["id"]))
            conn.execute(
                """INSERT INTO url_checks(domain, url, checked_at, http_status, final_url,
                   page_type, is_product, is_category, is_error, notes)
                   VALUES(?,?,?,?,?,?,0,0,0,?)""",
                (dc.domain, url, utcnow(), status, res.final_url, ex.page_type, ex.notes))
            conn.commit()
            return "nonproduct"

    with ThreadPoolExecutor(max_workers=lock_limit) as pool:
        futures = {pool.submit(worker, row): row for row in rows}
        for future in as_completed(futures):
            try:
                key = future.result()
            except Exception as exc:  # noqa: BLE001 — ошибка воркера не должна ронять прогон
                key = "errors"
                with DB_WRITE_LOCK:
                    log_error(conn, dc.domain, futures[future]["url"], "extract",
                              type(exc).__name__, str(exc))
                    conn.commit()
            stats[key] = stats.get(key, 0) + 1
            if time.time() - started > max_seconds:
                # мягкая остановка: отменяем ещё не начатые задачи
                for pending in futures:
                    pending.cancel()
                break

    progress = refresh_progress(conn, dc, "stage_c" if stats["extracted"] else "review")
    progress.update(stats)
    progress["deadline_reached"] = (time.time() - started) > max_seconds
    return progress
