"""Проверки статусов недоступных, активных и завершённых доменов."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crawler.config import load_domains  # noqa: E402
from crawler.status import (domain_status, progress_next_action, unavailable_status,
                            waiting_access_action)  # noqa: E402


class TestDomainStatus(unittest.TestCase):
    def test_unstarted_domain_waits_for_firecrawl_instead_of_done(self):
        cfg = next(item for item in load_domains() if item.domain == "komus.ru")
        status = domain_status(0, 0, 0, 0, 0, 0, notes=cfg.notes, channel=cfg.channel)
        self.assertEqual(status, "ЖДЁТ Firecrawl/разрешённый браузерный канал")

    def test_blocked_domain_with_saved_products_never_appears_complete(self):
        cfg = next(item for item in load_domains() if item.domain == "komus.ru")
        status = domain_status(100, 100, 100, 0, 0, 0,
                              notes=cfg.notes, channel=cfg.channel)
        self.assertEqual(status, "ЖДЁТ Firecrawl/разрешённый браузерный канал")
        self.assertEqual(progress_next_action("done", cfg.notes, cfg.channel), "waiting_access")

    def test_proxy_block_is_reported_as_waiting_for_ru_ip(self):
        cfg = next(item for item in load_domains() if item.domain == "palitra-vl.ru")
        status = unavailable_status(cfg.notes, cfg.channel)
        self.assertEqual(status, "ЖДЁТ RU-IP/residential proxy")
        self.assertIn("RU-IP/residential proxy", waiting_access_action(cfg.notes, cfg.channel))

    def test_unknown_zero_activity_is_not_marked_complete(self):
        status = domain_status(0, 0, 0, 0, 0, 0)
        self.assertEqual(status, "НЕТ ДАННЫХ (не разведан)")

    def test_active_queue_with_errors_remains_in_progress(self):
        status = domain_status(100, 50, 10, 0, 2, 40)
        self.assertEqual(status, "В РАБОТЕ (с ошибками)")

    def test_drained_queue_with_errors_is_completed_with_errors(self):
        status = domain_status(100, 100, 90, 2, 3, 0)
        self.assertEqual(status, "ЗАВЕРШЁН (с ошибками)")

    def test_captcha_note_never_suggests_bypass(self):
        action = waiting_access_action(
            "СТАТУС: ЖДЁТ КАНАЛА. Cloudflare; CAPTCHA не обходить.", "firecrawl"
        )
        self.assertIn("CAPTCHA не обходить", action)


if __name__ == "__main__":
    unittest.main()
