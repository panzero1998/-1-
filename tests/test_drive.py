"""Drive manifest order, gzip preparation and public upload-plan shape."""
from __future__ import annotations

import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crawler.drive import PUBLISH_MANIFEST, build_upload_plan, save_public_plan  # noqa: E402


class TestDrivePlan(unittest.TestCase):
    def test_manifest_order_gzip_and_public_plan(self):
        with tempfile.TemporaryDirectory(prefix="drive-plan-") as tmp:
            exports = Path(tmp)
            for source, _target, _mime, compress in PUBLISH_MANIFEST:
                path = exports / source
                path.parent.mkdir(parents=True, exist_ok=True)
                if source.endswith(".gz"):
                    with gzip.open(path, "wb") as fh:
                        fh.write(b"header\n")
                else:
                    path.write_text("header\n", encoding="utf-8")

            plan = build_upload_plan(exports, version=2)
            expected = [target.format(version=2) for _, target, _, _ in PUBLISH_MANIFEST]
            self.assertEqual([item["name"] for item in plan], expected)
            self.assertTrue(all(item["pause_after_seconds"] >= 16 for item in plan))
            self.assertTrue(all("drive_upload_plan" not in item["name"] for item in plan))
            for item in plan:
                if item["name"].endswith(".gz"):
                    with gzip.open(item["path"], "rb") as fh:
                        self.assertTrue(fh.read())

            public_path = save_public_plan(plan, exports / "drive_upload_plan_v2.json", 2)
            document = json.loads(public_path.read_text(encoding="utf-8"))
            self.assertEqual(document["version"], 2)
            self.assertEqual([item["name"] for item in document["upload_order"]], expected)
            self.assertEqual(document["upload_plan_file"]["name"], "drive_upload_plan_v2.json")
            self.assertEqual(document["upload_plan_file"]["upload_after"], expected[-1])
            self.assertEqual(document["upload_plan_file"]["pause_after_seconds"], 16)
            self.assertTrue(all("path" not in item for item in document["upload_order"]))


if __name__ == "__main__":
    unittest.main()
