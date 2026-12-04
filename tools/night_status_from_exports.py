"""Сборка NIGHT_STATUS.txt по готовым выгрузкам (без БД).

Нужна, когда прогон шёл в CI: база остаётся в артефактах, а отчёт и
выгрузки приезжают в репозиторий. Формат — раздел 11 промта.

    python tools/night_status_from_exports.py exports 1 --next-step "..."
"""
from __future__ import annotations

import argparse
import csv
import gzip
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from crawler.config import load_domains  # noqa: E402
from crawler.status import domain_status, waiting_access_action  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("exports", nargs="?", default="exports")
    parser.add_argument("version", nargs="?", default="1")
    parser.add_argument("--next-step", default="")
    parser.add_argument("--drive-files", default="")
    parser.add_argument("--config", default="")
    args = parser.parse_args()

    exports = Path(args.exports)
    version = args.version
    config_path = Path(args.config) if args.config else None
    try:
        configs = {item.domain: item for item in load_domains(config_path)}
    except (OSError, ValueError):
        configs = {}

    with open(exports / "crawl_progress.csv", encoding="utf-8", newline="") as fh:
        progress = list(csv.DictReader(fh))
    with_attrs: Counter = Counter()
    total_products = 0
    with open(exports / "products_full.csv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            total_products += 1
            if row["attributes_json"] not in ("{}", "", None):
                with_attrs[row["domain"]] += 1
    with open(exports / "product_attributes.jsonl", encoding="utf-8") as fh:
        total_attrs = sum(1 for _ in fh)
    with gzip.open(exports / "categories.csv.gz", "rt", encoding="utf-8", newline="") as fh:
        total_cats = sum(1 for _ in csv.DictReader(fh))

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [f"<отчёт по сбору — версия v{version}, {stamp}>",
             "Домен | DISCOVERED | VERIFIED | EXTRACTED (with_attrs) | DUPLICATES | ERRORS | QUEUE | Статус"]
    waiting_actions: list[str] = []
    for row in sorted(progress, key=lambda r: r["domain"]):
        config = configs.get(row["domain"])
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
        if action and not any((discovered, verified, extracted, duplicates)):
            waiting_actions.append(f"{row['domain']}: {action}")
        lines.append(
            f"{row['domain']} | {discovered} | {verified} | "
            f"{extracted} ({with_attrs.get(row['domain'], 0)}) | {duplicates} | "
            f"{errors} | {queue} | {status}"
        )
    lines.append("")
    lines.append(f"ИТОГО: товаров в базе: {total_products}; характеристик: {total_attrs}; "
                 f"категорий: {total_cats}.")
    lines.append(f"Карточек с характеристиками: {sum(with_attrs.values())} "
                 f"({round(100.0 * sum(with_attrs.values()) / total_products) if total_products else 0}%).")
    if waiting_actions:
        lines.append("Ожидают разрешённый канал: " + "; ".join(waiting_actions) + ".")
    if args.drive_files:
        lines.append("Плановая последовательность Drive: " + args.drive_files)
        lines.append(f"Файл плана drive_upload_plan_v{version}.json отправить последним; он не включён в собственный список.")
    if args.next_step:
        lines.append(f"Следующий шаг: {args.next_step}")
    elif waiting_actions:
        lines.append("Следующий шаг: " + "; ".join(waiting_actions) + ".")
    else:
        active_queue = [row["domain"] for row in progress
                        if int(row["queue_remaining"] or 0) > 0]
        step = ("продолжить очередь: " + ", ".join(active_queue) if active_queue
                else "выполнить ручную сверку 5–10 карточек и подтвердить SQLite/gzip-бэкап")
        lines.append("Следующий шаг: " + step + ".")
    text = "\n".join(lines) + "\n"
    out = exports / "NIGHT_STATUS.txt"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[ok] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
