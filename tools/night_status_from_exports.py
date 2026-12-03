"""Сборка NIGHT_STATUS.txt по готовым выгрузкам (без БД).

Нужна, когда прогон шёл в CI: база остаётся в артефактах, а отчёт и
выгрузки приезжают в репозиторий. Формат — раздел 11 промта.

    python tools/night_status_from_exports.py exports 1 --next-step "..."
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("exports", nargs="?", default="exports")
    parser.add_argument("version", nargs="?", default="1")
    parser.add_argument("--next-step", default="")
    parser.add_argument("--drive-files", default="")
    args = parser.parse_args()

    exports = Path(args.exports)
    version = args.version

    progress = list(csv.DictReader(open(exports / "crawl_progress.csv", encoding="utf-8")))
    with_attrs: Counter = Counter()
    total_products = 0
    with open(exports / "products_full.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            total_products += 1
            if row["attributes_json"] not in ("{}", "", None):
                with_attrs[row["domain"]] += 1
    total_attrs = sum(1 for _ in open(exports / "product_attributes.jsonl", encoding="utf-8"))
    with gzip.open(exports / "categories.csv.gz", "rt", encoding="utf-8") as fh:
        total_cats = sum(1 for _ in csv.DictReader(fh))

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [f"<отчёт по сбору — версия v{version}, {stamp}>",
             "Домен | DISCOVERED | VERIFIED | EXTRACTED (with_attrs) | DUPLICATES | ERRORS | QUEUE | Статус"]
    for row in sorted(progress, key=lambda r: r["domain"]):
        queue = int(row["queue_remaining"] or 0)
        errors = int(row["errors"] or 0)
        status = "ЗАВЕРШЁН" if queue == 0 else "В РАБОТЕ"
        if queue == 0 and errors:
            status = "ЗАВЕРШЁН (с ошибками)"
        lines.append(
            f"{row['domain']} | {row['discovered']} | {row['verified']} | "
            f"{row['extracted']} ({with_attrs.get(row['domain'], 0)}) | {row['duplicates']} | "
            f"{errors} | {queue} | {status}"
        )
    lines.append("")
    lines.append(f"ИТОГО: товаров в базе: {total_products}; характеристик: {total_attrs}; "
                 f"категорий: {total_cats}.")
    lines.append(f"Карточек с характеристиками: {sum(with_attrs.values())} "
                 f"({round(100.0 * sum(with_attrs.values()) / total_products) if total_products else 0}%).")
    if args.drive_files:
        lines.append("Выгружено в Drive: " + args.drive_files)
    if args.next_step:
        lines.append(f"Следующий шаг: {args.next_step}")
    text = "\n".join(lines) + "\n"
    out = exports / "NIGHT_STATUS.txt"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[ok] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
