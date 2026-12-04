"""Idempotent recovery of an earlier published export snapshot."""
from __future__ import annotations

import csv
import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crawler.db import init_db  # noqa: E402
from crawler.export import PRODUCT_FIELDS  # noqa: E402
from crawler.util import url_hash  # noqa: E402
from tools.merge_export_snapshot import merge_snapshot  # noqa: E402


class TestMergeExportSnapshot(unittest.TestCase):
    def test_additive_merge_preserves_current_values_and_is_idempotent(self):
        with tempfile.TemporaryDirectory(prefix="merge-snapshot-") as tmp:
            root = Path(tmp)
            db_path = root / "master.sqlite3"
            exports = root / "legacy"
            exports.mkdir()
            now = "2026-12-03T12:00:00Z"
            product_url = "https://example.ru/p/one"
            second_url = "https://example.ru/p/two"
            error_url = "https://example.ru/p/gone"
            pending_url = "https://example.ru/p/pending"
            conn = init_db(db_path)
            conn.execute(
                """INSERT INTO products(domain,url,title,price,attributes_json,checked_at)
                   VALUES(?,?,?,?,?,?)""",
                ("example.ru", product_url, "Current title", 99.0,
                 '{"Current":"yes"}', now),
            )
            conn.execute(
                """INSERT INTO categories(domain,url,name) VALUES(?,?,?)""",
                ("example.ru", "https://example.ru/category/a", None),
            )
            for url in (product_url, error_url, pending_url):
                conn.execute(
                    """INSERT INTO url_frontier(domain,url,url_hash,status,created_at,updated_at)
                       VALUES(?,?,?,'discovered',?,?)""",
                    ("example.ru", url, url_hash(url), now, now),
                )
            conn.execute(
                """INSERT INTO crawl_progress
                   (domain,discovered,verified,extracted,duplicates,errors,queue_remaining,last_update,next_action)
                   VALUES('example.ru',3,0,0,0,0,3,?,'stage_c')""",
                (now,),
            )
            conn.commit()
            conn.close()

            products = [
                {"id": "10", "domain": "example.ru", "url": product_url,
                 "title": "Legacy title", "brand": "Recovered brand", "price": "5",
                 "attributes_json": '{"Legacy":"yes"}', "checked_at": "2026-12-02T00:00:00Z"},
                {"id": "11", "domain": "example.ru", "url": second_url,
                 "title": "Second product", "price": "12.5", "attributes_json": '{"Size":"M"}',
                 "checked_at": "2026-12-02T00:00:00Z"},
            ]
            with open(exports / "products_full.csv", "w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=PRODUCT_FIELDS)
                writer.writeheader()
                writer.writerows(products)

            attrs = [
                {"product_id": 10, "domain": "example.ru", "url": product_url,
                 "attr_name": "Legacy", "attr_value": "yes", "attr_group": None},
                {"product_id": 11, "domain": "example.ru", "url": second_url,
                 "attr_name": "Size", "attr_value": "M", "attr_group": None},
            ]
            (exports / "product_attributes.jsonl").write_text(
                "".join(json.dumps(item) + "\n" for item in attrs), encoding="utf-8"
            )

            with open(exports / "verified_product_urls.csv", "w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(
                    fh, fieldnames=["url", "domain", "status", "priority", "page_type", "http_status", "last_checked"]
                )
                writer.writeheader()
                writer.writerows([
                    {"url": product_url, "domain": "example.ru", "status": "extracted",
                     "priority": 5, "page_type": "product", "http_status": 200, "last_checked": now},
                    {"url": second_url, "domain": "example.ru", "status": "extracted",
                     "priority": 5, "page_type": "product", "http_status": 200, "last_checked": now},
                ])

            with gzip.open(exports / "categories.csv.gz", "wt", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(
                    fh, fieldnames=["id", "domain", "url", "name", "parent_url", "level", "path", "source"]
                )
                writer.writeheader()
                writer.writerow({"id": 5, "domain": "example.ru", "url": "https://example.ru/category/a",
                                 "name": "Recovered category", "level": 1, "path": "A", "source": "legacy"})
                writer.writerow({"id": 6, "domain": "example.ru", "url": "https://example.ru/category/b",
                                 "name": "New category", "level": 1, "path": "B", "source": "legacy"})

            with open(exports / "crawl_errors.csv", "w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(
                    fh, fieldnames=["id", "domain", "url", "stage", "error_type", "message", "http_status", "occurred_at"]
                )
                writer.writeheader()
                writer.writerow({"id": 1, "domain": "example.ru", "url": error_url, "stage": "stage_b",
                                 "error_type": "http_404", "message": "not found", "http_status": 404,
                                 "occurred_at": now})
                writer.writerow({"id": 2, "domain": "example.ru", "url": "https://example.ru/p/timeout",
                                 "stage": "stage_c", "error_type": "timeout", "message": "timeout",
                                 "http_status": "", "occurred_at": now})

            # The historical export omitted the leading id in the header but
            # kept it in each row. The importer must realign this exact shape.
            with open(exports / "crawl_progress.csv", "w", encoding="utf-8", newline="") as fh:
                writer = csv.writer(fh)
                writer.writerow(["domain", "discovered", "verified", "extracted", "duplicates",
                                 "errors", "queue_remaining", "last_update", "next_action"])
                writer.writerow([1, "example.ru", 3, 1, 1, 0, 1, 1, now, "stage_c"])
                writer.writerow([2, "komus.ru", 0, 0, 0, 0, 0, 0, now, "done"])

            first = merge_snapshot(db_path, exports)
            second = merge_snapshot(db_path, exports)
            conn = init_db(db_path)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM products").fetchone()[0], 2)
            current = conn.execute("SELECT title,brand,price,attributes_json FROM products WHERE url=?",
                                   (product_url,)).fetchone()
            self.assertEqual(current["title"], "Current title")
            self.assertEqual(current["brand"], "Recovered brand")
            self.assertEqual(current["price"], 99.0)
            self.assertEqual(json.loads(current["attributes_json"]), {"Legacy": "yes", "Current": "yes"})
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM product_attributes").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM crawl_errors").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT status FROM url_frontier WHERE url=?", (error_url,)).fetchone()[0], "error")
            self.assertEqual(conn.execute("SELECT status FROM url_frontier WHERE url=?", (product_url,)).fetchone()[0], "extracted")
            progress = conn.execute("SELECT discovered,verified,extracted,errors,queue_remaining FROM crawl_progress WHERE domain='example.ru'").fetchone()
            self.assertEqual(tuple(progress), (4, 2, 2, 1, 1))
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM crawl_progress").fetchone()[0], 2)
            blocked = conn.execute(
                "SELECT next_action FROM crawl_progress WHERE domain='komus.ru'"
            ).fetchone()
            self.assertEqual(blocked["next_action"], "waiting_access")
            conn.close()

            self.assertEqual(first["products_inserted"], 1)
            self.assertEqual(first["products_enriched"], 1)
            self.assertEqual(first["terminal_404_410_marked"], 1)
            self.assertEqual(second["products_inserted"], 0)
            self.assertEqual(second["attributes_inserted"], 0)
            self.assertEqual(second["errors_inserted"], 0)


if __name__ == "__main__":
    unittest.main()
