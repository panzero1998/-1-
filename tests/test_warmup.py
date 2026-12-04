"""Warmup stays a single 50–60-card budget across reachable domains."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crawler.cli import allocate_warmup_limits  # noqa: E402


class TestWarmupAllocation(unittest.TestCase):
    def test_unavailable_domains_do_not_consume_the_budget(self):
        limits = allocate_warmup_limits(
            {"stenova.ru": 100, "karniz.ru": 100, "oboideco.ru": 100,
             "oboi-palitra.ru": 100, "999111.ru": 100,
             "komus.ru": 0, "leonardo.ru": 0, "palitra-vl.ru": 0,
             "climate-group.ru": 0},
            60,
        )
        self.assertEqual(sum(limits.values()), 60)
        self.assertEqual(set(limits), {"stenova.ru", "karniz.ru", "oboideco.ru",
                                       "oboi-palitra.ru", "999111.ru"})
        self.assertTrue(all(value == 12 for value in limits.values()))

    def test_small_queue_is_redistributed(self):
        limits = allocate_warmup_limits({"a.ru": 2, "b.ru": 100, "c.ru": 100}, 60)
        self.assertEqual(sum(limits.values()), 60)
        self.assertEqual(limits["a.ru"], 2)
        self.assertEqual(limits["b.ru"], 29)
        self.assertEqual(limits["c.ru"], 29)

    def test_cannot_allocate_more_than_available(self):
        self.assertEqual(allocate_warmup_limits({"a.ru": 12, "b.ru": 3}, 60),
                         {"a.ru": 12, "b.ru": 3})
        self.assertEqual(allocate_warmup_limits({"a.ru": 0}, 60), {})


if __name__ == "__main__":
    unittest.main()
