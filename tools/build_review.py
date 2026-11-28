#!/usr/bin/env python3
"""Merge local leads and the explicitly recorded manual web observations."""
import csv, json, zipfile
from pathlib import Path
import find_candidates as fc
import archive_sources as ar
import audit_decisions
ROOT=fc.ROOT
FILES=[ROOT/'results/new_candidates_browser_review.csv',ROOT/'results/rare_model_candidates.csv',ROOT/'results/pot_model_candidates.csv',ROOT/'results/garden_product_candidates.csv',ROOT/'results/dimensioned_garden_candidates.csv',ROOT/'results/model_code_candidates.csv',ROOT/'results/live_search_candidates.csv',ROOT/'results/packaging_discrepancies.csv']
OBS=ROOT/'results/manual_observations.json'
OUT=ROOT/'results/combined_results.csv'

def main():
 with OBS.open(encoding='utf-8') as f: obs=json.load(f)
 table={(r['SKU'],fc.canon(r['url'])):r for r in obs}
 rows=[]; found=set()
 for path in FILES:
  with path.open(encoding='utf-8-sig',newline='') as f:
   for r in csv.DictReader(f):
    k=(r['SKU'],fc.canon(r['прямая карточка']))
    if k in table:
     o=table[k];found.add(k)
     for field,value in o['fields'].items():
      if field not in fc.FIELDS:raise ValueError('unknown field '+field)
      r[field]=value
    audit_decisions.apply(r)
    rows.append(r)
 missing=set(table)-found
 if missing:raise ValueError('manual observations not found in candidate lists: '+str(missing))
 with zipfile.ZipFile(fc.HANDOFF) as z:
  q=list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('01_'))))
 attempts={(r['SKU'],r['Магазин']):int(r['Попыток'] or 0) for r in q}
 _,_,history=ar.source_data(); seen=set()
 for r in rows:
  pair=(r['SKU'],r['магазин']); url=fc.canon(r['прямая карточка']); key=pair+(url,)
  if pair not in attempts or not url:raise ValueError('Candidate outside queue or without URL: '+str(key))
  if url in history[pair]:raise ValueError('Historical product repeated: '+str(key))
  if key in seen:raise ValueError('Duplicate product candidate: '+str(key))
  seen.add(key)
 rows.sort(key=lambda r: attempts[(r['SKU'],r['магазин'])]>0)
 with OUT.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fc.FIELDS);w.writeheader();w.writerows(rows)
 print('Строк:',len(rows),'ручных проверок:',len(found))
if __name__=='__main__':main()
