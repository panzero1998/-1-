#!/usr/bin/env python3
"""Print the next N available pairs from the reserve, deterministically.

Reserve = rows of results/queue_coverage.csv minus
  1. pairs already present in results/combined_results.csv;
  2. pairs claimed by manual observations or preparation tables of cycle reports;
  3. duplicate SKU x shop rows.

A SKU may legitimately remain in reserve for another shop after one pair for
that SKU has been examined. The batch is taken in file order. Legacy reports use an unnumbered table
(`| SKU | Магазин | ... |`); newer reports may include a leading № column.
Both formats are parsed so a completed cycle cannot be accidentally selected
again just because its report predates the numbered-table convention.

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
LIVE = ROOT / 'results/live_search_candidates.csv'
REPORTS = ROOT / 'results'
SKU_RE = re.compile(r'(?<!\d)(\d{8})(?!\d)')
PAIR_RE = re.compile(r'^\|\s*\d+\s*\|\s*(\d{8})\s*\|\s*([^|]+?)\s*\|', re.M)
STORE_ALIASES = {
    'dns': 'DNS',
    'технодром': 'Технодром',
    'зеленый остров': 'Зелёный остров',
    'палитра': 'Палитра',
}


def _cells(line):
    """Split a pipe-delimited Markdown row into trimmed cells."""
    stripped = line.strip()
    if not stripped.startswith('|') or '|' not in stripped[1:]:
        return None
    return [cell.strip().strip('`* ') for cell in stripped.strip('|').split('|')]


def _store_names(value):
    normalized = value.casefold().replace('ё', 'е')
    return {canonical for alias, canonical in STORE_ALIASES.items() if alias in normalized}


def parse_report_claims(text):
    """Return SKU and (SKU, store) claims listed in report tables.

    Only Markdown tables with both an SKU header and a store/competitor header
    are considered. This supports both legacy and numbered preparation tables
    and avoids claiming SKUs that appear only in narrative text.
    """
    lines = text.splitlines()
    skus, pairs = set(), set()
    for index, line in enumerate(lines):
        header = _cells(line)
        if not header:
            continue
        sku_col = next((i for i, cell in enumerate(header)
                        if re.search(r'\bsku\b', cell, re.I)), None)
        store_col = next((i for i, cell in enumerate(header)
                          if re.search(r'магаз|store|конкурент', cell, re.I)), None)
        if sku_col is None or store_col is None:
            continue
        row_index = index + 1
        while row_index < len(lines):
            row = _cells(lines[row_index])
            if row is None:
                break
            row_index += 1
            if all(re.fullmatch(r':?-{3,}:?', cell.replace(' ', '')) for cell in row):
                continue
            if max(sku_col, store_col) >= len(row):
                continue
            row_skus = SKU_RE.findall(row[sku_col])
            stores = _store_names(row[store_col])
            for sku in row_skus:
                skus.add(sku)
                pairs.update((sku, store) for store in stores)
    # Retain compatibility with older numbered rows that may not have a clear
    # Markdown header, while still normalizing store names conservatively.
    for sku, raw_store in PAIR_RE.findall(text):
        stores = _store_names(raw_store)
        if stores:
            skus.add(sku)
            pairs.update((sku, store) for store in stores)
    return skus, pairs


def claimed_by_reports():
    """Return SKUs and (SKU, shop) pairs listed in cycle preparation tables."""
    skus, pairs = set(), set()
    for path in sorted(REPORTS.glob('cycle_*.md')):
        text = path.read_text(encoding='utf-8', errors='replace')
        report_skus, report_pairs = parse_report_claims(text)
        skus |= report_skus
        pairs |= report_pairs
    return skus, pairs


def remaining_pairs(queue, done_pairs):
    """Keep unfinished SKU × shop pairs even when another shop for that SKU is done."""
    reserve, seen = [], set()
    for row in queue:
        pair = (row['SKU'], row['магазин'])
        if pair in done_pairs or pair in seen:
            continue
        seen.add(pair)
        reserve.append(row)
    return reserve


def load_reserve(include_claimed=False):
    with QUEUE.open(encoding='utf-8-sig', newline='') as f:
        queue = list(csv.DictReader(f))
    done_pairs = set()
    with COMBINED.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            done_pairs.add((row['SKU'], row['магазин']))

    # Observations are keyed by SKU × URL. Map them back to their shop pair
    # through the live candidate table instead of suppressing every shop for a SKU.
    if OBS.exists() and LIVE.exists():
        with OBS.open(encoding='utf-8') as f:
            observed = {(item['SKU'], item['url']) for item in json.load(f)}
        with LIVE.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                if (row['SKU'], row['прямая карточка']) in observed:
                    done_pairs.add((row['SKU'], row['магазин']))

    if not include_claimed:
        _, report_pairs = claimed_by_reports()
        done_pairs |= report_pairs
    return remaining_pairs(queue, done_pairs)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--limit', type=int, default=10)
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--include-claimed', action='store_true',
                    help='ignore pair claims mentioned in cycle reports')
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
