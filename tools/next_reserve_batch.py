#!/usr/bin/env python3
"""Print the next N available pairs from the reserve, deterministically.

Reserve = rows of results/queue_coverage.csv minus
  1. pairs already present in results/combined_results.csv;
  2. SKU already examined (present in combined_results.csv or manual_observations.json);
  3. duplicate SKU x shop rows.

The batch is taken in file order, so every parallel chat that runs this script
sees the same next-10 portion and the same "claimed" list once a chat has
rebuilt combined_results.csv after recording its observations.

Pairs and SKUs already covered by any cycle report in results/cycle_*.md are
also skipped ("claimed"), so a chat that lands after a parallel chat has pushed
its report still takes a distinct portion.

Usage: python3 tools/next_reserve_batch.py [--limit 10] [--json] [--include-claimed]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / 'results/queue_coverage.csv'
COMBINED = ROOT / 'results/combined_results.csv'
OBS = ROOT / 'results/manual_observations.json'
REPORTS = ROOT / 'results'
PAIR_RE = re.compile(r'^\|\s*\d+\s*\|\s*(\d{8})\s*\|\s*([^|]+?)\s*\|', re.M)


def claimed_by_reports():
    """SKUs and (SKU, shop) pairs already examined in any cycle report."""
    skus, pairs = set(), set()
    for path in sorted(REPORTS.glob('cycle_*.md')):
        text = path.read_text(encoding='utf-8', errors='replace')
        # Only SKUs/pairs listed in the preparation table count as examined;
        # SKUs merely mentioned in prose are not claimed.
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
        pair = (r['SKU'], r['магазин'])
        if pair in done_pairs or r['SKU'] in done_skus or pair in seen:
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
        print(json.dumps([{k: r.get(k) for k in ('SKU', 'магазин', 'исходное название',
                                                 'исходная ссылка')} for r in batch],
                         ensure_ascii=False, indent=2))
        return 0
    for i, r in enumerate(batch, 1):
        print(f"{i:>2}. {r['SKU']} x {r['магазин']}: {r['исходное название']}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
