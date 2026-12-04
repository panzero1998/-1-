"""Status exports show real access waits and the exact Drive order."""
from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crawler.db import init_db  # noqa: E402
from crawler.export import export_all  # noqa: E402


class TestExportStatus(unittest.TestCase):
    def test_status_does_not_claim_upload_or_complete_blocked_domains(self):
        with tempfile.TemporaryDirectory(prefix="status-export-") as tmp:
            root = Path(tmp)
            conn = init_db(root / "master.sqlite3")
            conn.execute(
                """INSERT INTO crawl_progress
                   (domain,discovered,verified,extracted,duplicates,errors,queue_remaining,last_update,next_action)
                   VALUES('komus.ru',0,0,0,0,0,0,'2026-12-03T00:00:00Z','done')"""
            )
            conn.commit()
            exports = root / "exports"
            export_all(conn, exports, version=2, next_step="manual review")
            conn.close()

            text = (exports / "NIGHT_STATUS.txt").read_text(encoding="utf-8")
            expected = (
                "NIGHT_STATUS_v2.txt, products_full_v2.csv, product_attributes_v2.jsonl, "
                "crawl_progress_v2.csv, crawl_errors_v2.csv.gz, "
                "verified_product_urls_v2.csv.gz, categories_v2.csv.gz"
            )
            self.assertIn(expected, text)
            self.assertIn("drive_upload_plan_v2.json отправить последним", text)
            self.assertIn("ЖДЁТ Firecrawl/разрешённый браузерный канал", text)
            self.assertIn("Плановая последовательность Drive", text)
            self.assertNotIn("Выгружено в Drive", text)
            self.assertNotIn("komus.ru | 0 | 0 | 0 (0) | 0 | 0 | 0 | ЗАВЕРШЁН", text)
            with open(exports / "crawl_progress.csv", encoding="utf-8", newline="") as fh:
                progress = {row["domain"]: row for row in csv.DictReader(fh)}
            self.assertEqual(progress["komus.ru"]["next_action"], "waiting_access")


if __name__ == "__main__":
    unittest.main()
