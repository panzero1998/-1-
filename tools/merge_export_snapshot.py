"""Merge a previously published CSV/JSONL snapshot into the SQLite master.

The import is additive and idempotent: existing current values win, missing
product fields are filled from the snapshot, and no rows are deleted.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from crawler.config import load_domains  # noqa: E402
from crawler.db import init_db  # noqa: E402
from crawler.export import PRODUCT_FIELDS  # noqa: E402
from crawler.status import progress_next_action  # noqa: E402
from crawler.util import url_hash, utcnow  # noqa: E402


def _int(value: str | int | None) -> int | None:
    if value in (None, ""):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _float(value: str | float | None) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _product_value(field: str, value: str | None):
    if field == "price":
        return _float(value)
    if field == "http_status":
        return _int(value)
    if field == "attributes_json" and value in (None, ""):
        return "{}"
    return value if value not in (None, "") else None


def _dict_json(value) -> dict:
    if isinstance(value, dict):
        return value
    try:
        parsed = json.loads(value or "{}")
    except (TypeError, json.JSONDecodeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _merge_products(conn: sqlite3.Connection, exports: Path) -> tuple[int, int]:
    inserted = enriched = 0
    columns = [name for name in PRODUCT_FIELDS if name != "id"]
    sql_columns = ",".join(columns)
    placeholders = ",".join("?" for _ in columns)
    insert_sql = f"INSERT OR IGNORE INTO products ({sql_columns}) VALUES ({placeholders})"

    with open(exports / "products_full.csv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            url = (row.get("url") or "").strip()
            domain = (row.get("domain") or "").strip()
            if not url or not domain:
                continue
            values = {field: _product_value(field, row.get(field)) for field in columns}
            values["url"] = url
            values["domain"] = domain
            cursor = conn.execute(insert_sql, [values[field] for field in columns])
            if cursor.rowcount:
                inserted += 1
                continue

            current = conn.execute(
                f"SELECT {sql_columns} FROM products WHERE url=?", (url,)
            ).fetchone()
            if current is None:
                continue
            updates = {}
            for field in columns:
                incoming = values[field]
                existing = current[field]
                if field == "attributes_json":
                    current_attrs = _dict_json(existing)
                    legacy_attrs = _dict_json(incoming)
                    combined = dict(legacy_attrs)
                    combined.update(current_attrs)
                    encoded = json.dumps(combined, ensure_ascii=False, separators=(",", ":"))
                    if encoded != (existing or "{}"):
                        updates[field] = encoded
                elif field not in {"domain", "url"} and existing in (None, "") and incoming not in (None, ""):
                    updates[field] = incoming
            if updates:
                assignments = ",".join(f"{field}=?" for field in updates)
                conn.execute(f"UPDATE products SET {assignments} WHERE url=?",
                             [*updates.values(), url])
                enriched += 1

    return inserted, enriched


def _merge_attributes(conn: sqlite3.Connection, exports: Path) -> int:
    inserted = 0
    with open(exports / "product_attributes.jsonl", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            url = row.get("url")
            name = row.get("attr_name")
            value = row.get("attr_value")
            if not url or not name or value in (None, ""):
                continue
            product = conn.execute("SELECT id FROM products WHERE url=?", (url,)).fetchone()
            if product is None:
                continue
            cursor = conn.execute(
                """INSERT OR IGNORE INTO product_attributes
                   (product_id, domain, url, attr_name, attr_value, attr_group)
                   VALUES(?,?,?,?,?,?)""",
                (product["id"], row.get("domain"), url, name, str(value), row.get("attr_group")),
            )
            inserted += max(cursor.rowcount, 0)
    return inserted


def _merge_categories(conn: sqlite3.Connection, exports: Path) -> int:
    inserted = enriched = 0
    with gzip.open(exports / "categories.csv.gz", "rt", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            domain, url = (row.get("domain") or "").strip(), (row.get("url") or "").strip()
            if not domain or not url:
                continue
            level = _int(row.get("level"))
            existing = conn.execute(
                "SELECT name,parent_url,level,path,source FROM categories WHERE domain=? AND url=?",
                (domain, url),
            ).fetchone()
            values = {
                "name": row.get("name") or None,
                "parent_url": row.get("parent_url") or None,
                "level": level,
                "path": row.get("path") or None,
                "source": row.get("source") or None,
            }
            if existing is None:
                conn.execute(
                    """INSERT OR IGNORE INTO categories
                       (domain,url,name,parent_url,level,path,source) VALUES(?,?,?,?,?,?,?)""",
                    (domain, url, values["name"], values["parent_url"], level,
                     values["path"], values["source"]),
                )
                inserted += 1
                continue
            updates = {key: value for key, value in values.items()
                       if existing[key] in (None, "") and value not in (None, "")}
            if updates:
                assignments = ",".join(f"{key}=?" for key in updates)
                conn.execute(f"UPDATE categories SET {assignments} WHERE domain=? AND url=?",
                             [*updates.values(), domain, url])
                enriched += 1
    return inserted, enriched


def _merge_errors(conn: sqlite3.Connection, exports: Path) -> tuple[int, int]:
    columns = ("domain", "url", "stage", "error_type", "message", "http_status", "occurred_at")
    existing = {tuple(row) for row in conn.execute(
        "SELECT domain,url,stage,error_type,message,http_status,occurred_at FROM crawl_errors"
    )}
    inserted = terminal_frontier_updates = 0
    with open(exports / "crawl_errors.csv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            values = [row.get(key) or None for key in columns]
            values[5] = _int(values[5])
            key = tuple(values)
            if key not in existing:
                conn.execute(
                    """INSERT INTO crawl_errors
                       (domain,url,stage,error_type,message,http_status,occurred_at)
                       VALUES(?,?,?,?,?,?,?)""",
                    values,
                )
                existing.add(key)
                inserted += 1

            domain, url, _, error_type, _, http_status, occurred_at = values
            terminal = http_status in (404, 410) or (error_type or "").lower() in {
                "http_404", "http_410"
            }
            if not terminal or not domain or not url:
                continue
            hashed = url_hash(url)
            frontier = conn.execute(
                "SELECT id,status FROM url_frontier WHERE url_hash=?", (hashed,)
            ).fetchone()
            if frontier and frontier["status"] == "discovered":
                conn.execute(
                    """UPDATE url_frontier SET status='error', last_checked=?, http_status=?,
                       final_url=?, page_type='error', updated_at=? WHERE id=?""",
                    (occurred_at, http_status or (404 if "404" in (error_type or "") else 410),
                     url, occurred_at, frontier["id"]),
                )
                terminal_frontier_updates += 1
    return inserted, terminal_frontier_updates


def _merge_verified_urls(conn: sqlite3.Connection, exports: Path) -> tuple[int, int]:
    inserted = upgraded = 0
    with open(exports / "verified_product_urls.csv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            url = (row.get("url") or "").strip()
            domain = (row.get("domain") or "").strip()
            if not url or not domain:
                continue
            status = row.get("status") if row.get("status") in {"extracted", "duplicate"} else "extracted"
            hashed = url_hash(url)
            checked_at = row.get("last_checked") or utcnow()
            current = conn.execute(
                "SELECT id,status FROM url_frontier WHERE url_hash=?", (hashed,)
            ).fetchone()
            if current is None:
                conn.execute(
                    """INSERT OR IGNORE INTO url_frontier
                       (domain,url,url_hash,status,priority,attempts,last_checked,http_status,
                        final_url,page_type,source,created_at,updated_at)
                       VALUES(?,?,?,?,?,0,?,?,?,?,?,?,?)""",
                    (domain, url, hashed, status, _int(row.get("priority")) or 5, checked_at,
                     _int(row.get("http_status")), url, row.get("page_type") or "product",
                     "legacy-export", checked_at, checked_at),
                )
                inserted += 1
            elif current["status"] == "discovered":
                conn.execute(
                    """UPDATE url_frontier SET status=?, last_checked=?, http_status=?,
                       final_url=?, page_type=?, source=COALESCE(source,?), updated_at=? WHERE id=?""",
                    (status, checked_at, _int(row.get("http_status")), url,
                     row.get("page_type") or "product", "legacy-export", checked_at, current["id"]),
                )
                upgraded += 1
    return inserted, upgraded


PROGRESS_FIELDS = (
    "domain", "discovered", "verified", "extracted", "duplicates", "errors",
    "queue_remaining", "last_update", "next_action",
)


def _normalise_progress_row(row: dict) -> dict:
    """Repair the known legacy CSV whose header omitted the leading id column.

    The old export had nine header names but wrote ten values per row. In that
    format DictReader sees domain='8', discovered='999111.ru', and stores the
    final next_action in row[None]. Re-map only this unambiguous shifted shape;
    leave any other malformed record visible and untouched.
    """
    first = (row.get("domain") or "").strip()
    second = (row.get("discovered") or "").strip()
    extras = row.get(None) or []
    if first.isdigit() and "." in second and len(extras) == 1:
        raw_values = [row.get(field) for field in PROGRESS_FIELDS] + list(extras)
        if len(raw_values) == len(PROGRESS_FIELDS) + 1:
            shifted = dict(zip(("id",) + PROGRESS_FIELDS, raw_values))
            return {field: shifted.get(field) for field in PROGRESS_FIELDS}
    return row


def _merge_progress(conn: sqlite3.Connection, exports: Path) -> int:
    merged = 0
    domain_configs = {item.domain: item for item in load_domains()}
    current_rows = {
        row["domain"]: row for row in conn.execute("SELECT * FROM crawl_progress")
    }
    product_counts = {
        row["domain"]: row["n"]
        for row in conn.execute("SELECT domain,COUNT(*) AS n FROM products GROUP BY domain")
    }
    for row in conn.execute(
        """SELECT domain, COUNT(*) AS n FROM url_frontier
           WHERE status='extracted' GROUP BY domain"""
    ):
        product_counts[row["domain"]] = max(product_counts.get(row["domain"], 0), row["n"])

    with open(exports / "crawl_progress.csv", encoding="utf-8", newline="") as fh:
        for raw_row in csv.DictReader(fh):
            legacy = _normalise_progress_row(raw_row)
            domain = (legacy.get("domain") or "").strip()
            if not domain:
                continue
            current = current_rows.get(domain)
            discovered = max(_int(legacy.get("discovered")) or 0,
                             int(current["discovered"] or 0) if current else 0,
                             conn.execute("SELECT COUNT(*) FROM url_frontier WHERE domain=?",
                                          (domain,)).fetchone()[0])
            extracted = max(_int(legacy.get("extracted")) or 0,
                            int(current["extracted"] or 0) if current else 0,
                            product_counts.get(domain, 0))
            duplicates = max(_int(legacy.get("duplicates")) or 0,
                             int(current["duplicates"] or 0) if current else 0,
                             conn.execute("SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='duplicate'",
                                          (domain,)).fetchone()[0])
            errors = max(_int(legacy.get("errors")) or 0,
                         int(current["errors"] or 0) if current else 0,
                         conn.execute("SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='error'",
                                      (domain,)).fetchone()[0])
            verified = max(_int(legacy.get("verified")) or 0,
                           int(current["verified"] or 0) if current else 0,
                           extracted)
            queue = conn.execute(
                "SELECT COUNT(*) FROM url_frontier WHERE domain=? AND status='discovered'",
                (domain,),
            ).fetchone()[0]
            last_update = (current["last_update"] if current and current["last_update"]
                           else legacy.get("last_update") or utcnow())
            config = domain_configs.get(domain)
            next_action = progress_next_action(
                "stage_c" if queue else ("review" if errors else "done"),
                notes=config.notes if config else "",
                channel=config.channel if config else "",
            )
            conn.execute(
                """INSERT INTO crawl_progress
                   (domain,discovered,verified,extracted,duplicates,errors,queue_remaining,last_update,next_action)
                   VALUES(?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(domain) DO UPDATE SET discovered=excluded.discovered,
                     verified=excluded.verified, extracted=excluded.extracted,
                     duplicates=excluded.duplicates, errors=excluded.errors,
                     queue_remaining=excluded.queue_remaining, last_update=excluded.last_update,
                     next_action=excluded.next_action""",
                (domain, discovered, verified, extracted, duplicates, errors, queue,
                 last_update, next_action),
            )
            merged += 1
    return merged


def merge_snapshot(db_path: Path, exports: Path) -> dict[str, int]:
    """Import one legacy export snapshot additively and idempotently."""
    conn = init_db(db_path)
    try:
        conn.execute("BEGIN")
        p_new, p_enriched = _merge_products(conn, exports)
        a_new = _merge_attributes(conn, exports)
        c_new, c_enriched = _merge_categories(conn, exports)
        u_new, u_upgraded = _merge_verified_urls(conn, exports)
        e_new, terminal = _merge_errors(conn, exports)
        progress = _merge_progress(conn, exports)
        conn.commit()
        return {
            "products_inserted": p_new,
            "products_enriched": p_enriched,
            "attributes_inserted": a_new,
            "categories_inserted": c_new,
            "categories_enriched": c_enriched,
            "verified_urls_inserted": u_new,
            "verified_urls_upgraded": u_upgraded,
            "errors_inserted": e_new,
            "terminal_404_410_marked": terminal,
            "progress_rows_merged": progress,
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    parser.add_argument("--exports", required=True)
    args = parser.parse_args()
    summary = merge_snapshot(Path(args.db), Path(args.exports))
    print("Legacy export merge: " + ", ".join(f"{key}={value}" for key, value in summary.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
