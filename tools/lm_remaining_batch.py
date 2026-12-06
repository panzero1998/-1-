#!/usr/bin/env python3
"""Print the next N unchecked items from the "remaining to search" ЛМ list.

Source = results/lm_ostalos_iskat_433_2026-12-06.csv
Columns: Артикул ЛМ, Название товара, Ссылка Лемана, Магазин для поиска.

Skips:
  1. SKUs already present in results/combined_results.csv;
  2. SKUs already observed in results/manual_observations.json;
  3. SKUs already examined in any results/cycle_*.md report (claimed);
  4. duplicate SKU rows.

Usage: python3 tools/lm_remaining_batch.py [--limit 10] [--json] [--include-claimed]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / 'results/lm_ostalos_iskat_433_2026-12-06.csv'
COMBINED = ROOT / 'results/combined_results.csv'
OBS = ROOT / 'results/manual_observations.json'
REPORTS = ROOT / 'results'
PAIR_RE = re.compile(r'^\|\s*\d+\s*\|\s*(\d{8})\s*\|\s*([^|]+?)\s*\|', re.M)


def claimed_by_reports():
    """SKUs and (SKU, shop) pairs already examined in any cycle report."""
    skus, pairs = set(), set()
    for path in sorted(REPORTS.glob('cycle_*.md')):
        text = path.read_text(encoding='utf-8', errors='replace')
        for sku, shop in PAIR_RE.findall(text):
            skus.add(sku)
            pairs.add((sku, shop.strip()))
    return skus, pairs


def load_reserve(include_claimed=False):
    with QUEUE.open(encoding='utf-8-sig', newline='') as f:
        queue = list(csv.DictReader(f))
    done_pairs, done_skus = set(), set()
    with COMBINED.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            done_pairs.add((r['SKU'], r['магазин']))
            done_skus.add(r['SKU'])
    if OBS.exists():
        with OBS.open(encoding='utf-8-sig') as f:
            done_skus |= {o['SKU'] for o in json.load(f)}
    if not include_claimed:
        rep_skus, rep_pairs = claimed_by_reports()
        done_skus |= rep_skus
        done_pairs |= rep_pairs
    reserve, seen = [], set()
    for r in queue:
        sku = r['Артикул ЛМ'].strip()
        shop = r['Магазин для поиска'].strip()
        pair = (sku, shop)
        if pair in done_pairs or sku in done_skus or pair in seen:
            continue
        seen.add(pair)
        reserve.append(r)
    return reserve


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--limit', type=int, default=10)
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--include-claimed', action='store_true',
                    help='ignore SKUs/pairs mentioned in cycle reports')
    args = ap.parse_args(argv)
    batch = load_reserve(args.include_claimed)[:args.limit]
    if args.json:
        print(json.dumps([{'SKU': r['Артикул ЛМ'].strip(),
                          'магазин': r['Магазин для поиска'].strip(),
                          'исходное название': r['Название товара'],
                          'исходная ссылка': r['Ссылка Лемана']}
                         for r in batch], ensure_ascii=False, indent=2))
        return 0
    for i, r in enumerate(batch, 1):
        print(f"{i:>2}. {r['Артикул ЛМ']} x {r['Магазин для поиска']}: {r['Название товара']}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
