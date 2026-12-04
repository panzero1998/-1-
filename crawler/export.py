"""Выгрузки: NIGHT_STATUS, products_full.csv, product_attributes.jsonl и др."""
from __future__ import annotations

import csv
import gzip
import json
import sqlite3
from pathlib import Path

from .config import load_domains
from .drive import PUBLISH_MANIFEST
from .status import domain_status, progress_next_action, waiting_access_action
from .util import utcnow

PRODUCT_FIELDS = [
    "id", "domain", "url", "canonical_url", "title", "brand", "manufacturer_article",
    "seller_article", "model", "barcode", "category", "subcategory", "category_path",
    "price", "currency", "availability", "region", "http_status", "final_url",
    "page_type", "source", "checked_at", "attributes_json", "description", "image_url",
]


def _write_csv(path: Path, header: list[str], rows) -> int:
    count = 0
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def export_products(conn: sqlite3.Connection, exports: Path) -> int:
    exports.mkdir(parents=True, exist_ok=True)
    rows = conn.execute(f"SELECT {', '.join(PRODUCT_FIELDS)} FROM products ORDER BY id")
    return _write_csv(exports / "products_full.csv", PRODUCT_FIELDS, (list(r) for r in rows))


def export_attributes(conn: sqlite3.Connection, exports: Path) -> int:
    exports.mkdir(parents=True, exist_ok=True)
    path = exports / "product_attributes.jsonl"
    count = 0
    with open(path, "w", encoding="utf-8") as fh:
        rows = conn.execute(
            """SELECT product_id, domain, url, attr_name, attr_value, attr_group
               FROM product_attributes ORDER BY product_id, attr_name""")
        for row in rows:
            fh.write(json.dumps({
                "product_id": row["product_id"], "domain": row["domain"], "url": row["url"],
                "attr_name": row["attr_name"], "attr_value": row["attr_value"],
                "attr_group": row["attr_group"],
            }, ensure_ascii=False) + "\n")
            count += 1
    return count


def export_verified_urls(conn: sqlite3.Connection, exports: Path) -> int:
    exports.mkdir(parents=True, exist_ok=True)
    rows = conn.execute(
        """SELECT url, domain, status, priority, page_type, http_status, last_checked
           FROM url_frontier WHERE status IN ('extracted','duplicate')
           ORDER BY domain, url""")
    header = ["url", "domain", "status", "priority", "page_type", "http_status", "last_checked"]
    return _write_csv(exports / "verified_product_urls.csv", header, (list(r) for r in rows))


def export_categories(conn: sqlite3.Connection, exports: Path) -> int:
    exports.mkdir(parents=True, exist_ok=True)
    path = exports / "categories.csv.gz"
    count = 0
    with gzip.open(path, "wt", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "domain", "url", "name", "parent_url", "level", "path", "source"])
        for row in conn.execute("SELECT * FROM categories ORDER BY domain, id"):
            writer.writerow([row[k] for k in ("id", "domain", "url", "name", "parent_url",
                                              "level", "path", "source")])
            count += 1
    return count


def export_progress(conn: sqlite3.Connection, exports: Path) -> int:
    exports.mkdir(parents=True, exist_ok=True)
    header = ["id", "domain", "discovered", "verified", "extracted", "duplicates", "errors",
              "queue_remaining", "last_update", "next_action"]
    rows = conn.execute(
        """SELECT id, domain, discovered, verified, extracted, duplicates, errors,
                  queue_remaining, last_update, next_action
           FROM crawl_progress ORDER BY domain""")
    try:
        configs = {item.domain: item for item in load_domains()}
    except (OSError, ValueError):
        configs = {}

    def normalized_rows():
        for row in rows:
            values = list(row)
            config = configs.get(row["domain"])
            if config:
                values[-1] = progress_next_action(values[-1], config.notes, config.channel)
            yield values

    return _write_csv(exports / "crawl_progress.csv", header, normalized_rows())


def export_errors(conn: sqlite3.Connection, exports: Path) -> int:
    exports.mkdir(parents=True, exist_ok=True)
    header = ["id", "domain", "url", "stage", "error_type", "message", "http_status", "occurred_at"]
    rows = conn.execute("SELECT * FROM crawl_errors ORDER BY id")
    return _write_csv(exports / "crawl_errors.csv", header, (list(r) for r in rows))


def build_status(conn: sqlite3.Connection, version: int, drive_files: list[str] | None = None,
                 next_step: str = "") -> str:
    """Собирает сводный отчёт; домены без данных не объявляет завершёнными."""
    with_attrs = {
        row["domain"]: row["n"]
        for row in conn.execute(
            """SELECT domain, COUNT(*) AS n FROM products
               WHERE attributes_json IS NOT NULL AND attributes_json NOT IN ('{}','')
               GROUP BY domain""")
    }
    try:
        configs = {item.domain: item for item in load_domains()}
    except (OSError, ValueError):
        configs = {}
    progress_rows = list(conn.execute("SELECT * FROM crawl_progress ORDER BY domain"))
    waiting_actions: list[str] = []
    lines = [f"<отчёт по сбору — версия v{version}, {utcnow()}>",
             "Домен | DISCOVERED | VERIFIED | EXTRACTED (with_attrs) | DUPLICATES | ERRORS | QUEUE | Статус"]
    for row in progress_rows:
        domain = row["domain"]
        config = configs.get(domain)
        notes = config.notes if config else ""
        channel = config.channel if config else ""
        discovered = int(row["discovered"] or 0)
        verified = int(row["verified"] or 0)
        extracted = int(row["extracted"] or 0)
        duplicates = int(row["duplicates"] or 0)
        errors = int(row["errors"] or 0)
        queue = int(row["queue_remaining"] or 0)
        status = domain_status(discovered, verified, extracted, duplicates, errors, queue,
                               notes=notes, channel=channel)
        action = waiting_access_action(notes, channel)
        if action:
            waiting_actions.append(f"{domain}: {action}")
        lines.append(
            f"{domain} | {discovered} | {verified} | "
            f"{extracted} ({with_attrs.get(domain, 0)}) | {duplicates} | "
            f"{errors} | {queue} | {status}"
        )
    total_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    total_attrs = conn.execute("SELECT COUNT(*) FROM product_attributes").fetchone()[0]
    total_cats = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    total_with_attrs = sum(with_attrs.values())
    lines.append("")
    lines.append(f"ИТОГО: товаров в базе: {total_products}; характеристик: {total_attrs}; "
                 f"категорий: {total_cats}.")
    lines.append(f"Карточек с характеристиками: {total_with_attrs} "
                 f"({round(100.0 * total_with_attrs / total_products) if total_products else 0}%).")
    if waiting_actions:
        lines.append("Ожидают разрешённый канал: " + "; ".join(waiting_actions) + ".")
    if drive_files:
        lines.append("Плановая последовательность Drive: " + ", ".join(drive_files))
        lines.append(f"Файл плана drive_upload_plan_v{version}.json отправить последним; он не включён в собственный список.")
    if next_step:
        lines.append(f"Следующий шаг: {next_step}")
    return "\n".join(lines) + "\n"


def export_all(conn: sqlite3.Connection, exports_dir: Path, version: int,
               next_step: str = "") -> dict:
    """Пересобирает весь набор выгрузок и возвращает сводку по файлам."""
    exports = Path(exports_dir)
    exports.mkdir(parents=True, exist_ok=True)
    summary = {
        "products_full.csv": export_products(conn, exports),
        "product_attributes.jsonl": export_attributes(conn, exports),
        "verified_product_urls.csv": export_verified_urls(conn, exports),
        "categories.csv.gz": export_categories(conn, exports),
        "crawl_progress.csv": export_progress(conn, exports),
        "crawl_errors.csv": export_errors(conn, exports),
    }
    drive_files = [target.format(version=version)
                   for _source, target, _mime, _compress in PUBLISH_MANIFEST]
    status = build_status(conn, version, drive_files=drive_files, next_step=next_step)
    (exports / "NIGHT_STATUS.txt").write_text(status, encoding="utf-8")
    summary["NIGHT_STATUS.txt"] = 1
    return summary
