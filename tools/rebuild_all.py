#!/usr/bin/env python3
"""Rebuild in dependency order while sharing immutable archive data in memory.

Run as a fresh process each time: input and cache must not be modified mid-run.
Manual network observations remain static and are not revalidated by this script.
"""
import time
import find_candidates
import find_rare_candidates
import find_pot_candidates
import find_garden_products
import find_dimensioned_garden
import find_model_codes
import find_packaging_discrepancies
import build_review
import coverage_report

STAGES = (find_candidates, find_rare_candidates, find_pot_candidates,
          find_garden_products, find_dimensioned_garden, find_model_codes,
          find_packaging_discrepancies, build_review, coverage_report)

if __name__ == '__main__':
    start = time.monotonic()
    for stage in STAGES:
        print('\n===', stage.__name__, '===', flush=True)
        stage.main()
    print('Время, с:', round(time.monotonic() - start, 1))
