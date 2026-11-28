#!/usr/bin/env python3
"""Offline, bounded threaded discovery over all archived shop cards.

The 14,010 jobs are independent pair × three archive shards; they are not
14,010 OS threads or network requests. Output is a ranked review queue, never
an assertion of equivalence, current stock, or even an active page.
"""
import asyncio, concurrent.futures as futures
import collections, csv, math, re, time
import find_candidates as fc
import archive_sources as ar
from find_rare_candidates import measure

SHARDS=3
THREADS=32
OUT=fc.ROOT/'results/parallel_search_leads.csv'
COMMON=set('набор комплект садов садова садовое садовый растени растен цветоч цвето цветы универс универ пласт пластик пластмассов метал металли цвет черный белый серый зелены коричневый набор светлый темный товар россии размер готовый декоративный садовый металлический средство разный'.split())
def words(s):
 s=fc.clean(s)
 return {x[:6] for x in re.findall(r'[a-zа-я]{5,}',s) if x[:5] not in fc.STOP and x not in COMMON and x[:6] not in COMMON}
def quantity(s):
 # Horsepower is not a litre measurement; discard it before parsing units.
 return measure(re.sub(r'(?i)(?<!\w)\d+(?:[.,]\d+)?\s*л\s*\.\s*с\s*\.?', ' ', s))
def main():
 start=time.monotonic();q,fresh,history=ar.source_data();data=ar.cards();seen=ar.existing(['combined_results.csv'])
 indexes={};freq={}
 for shop, cards in data.items():
  inds=[collections.defaultdict(list) for _ in range(SHARDS)];n=collections.Counter()
  for i,p in enumerate(cards):
   if not p['url'] or not p['name']:continue
   for w in words(p['name']):inds[i%SHARDS][w].append(i);n[w]+=1
  indexes[shop]=inds;freq[shop]=n
 def job(arg):
  r,shard=arg;shop=r['Магазин']; f=fresh.get((r['SKU'],shop),{}); name=r['Товар Лемана'] or f.get('Название товара Лемана','');ws=words(name);qu=quantity(name)
  if not name or not ws:return []
  counts=collections.Counter()
  for w in ws:
   if freq[shop][w]>150:continue
   for i in indexes[shop][shard].get(w,()):counts[i]+=1
  found=[]
  for i,n in counts.items():
   if n<2:continue
   p=data[shop][i];u=fc.canon(p['url']);key=(r['SKU'],shop,u)
   if not u or key in seen or u in history[(r['SKU'],shop)]:continue
   if fc.is_component(name)!=fc.is_component(p['name']):continue
   a,b=fc.primary_type(name),fc.primary_type(p['name'])
   if a and b and a!=b:continue
   pq=quantity(p['name']);common=ws&words(p['name']); sharedq=qu&pq
   conflict=any({v for d,v in qu if d==dim} and {v for d,v in pq if d==dim} and not ({v for d,v in qu if d==dim}&{v for d,v in pq if d==dim}) for dim in ('mass_g','vol_ml','count'))
   if conflict:continue
   if a in ('кашпо','горшок') and not fc.litres(name).intersection(fc.litres(p['name'])):continue
   rarity=sum(math.log(1+len(data[shop])/max(freq[shop][w],1)) for w in common if freq[shop][w]<=150)
   score=rarity+3*bool(sharedq)+3*bool(a and a==b)
   found.append((score,r,f,p,common,sharedq))
  return sorted(found,key=lambda x:-x[0])[:8]
 jobs=[(r,s) for r in q for s in range(SHARDS)]; results=[]; submitted=len(jobs)
 async def dispatch():
  # One coroutine per pair/shard, with actual CPU work bounded by a thread pool.
  # Coroutines can wait simultaneously; they are not OS threads or network workers.
  active=0; peak=0
  loop=asyncio.get_running_loop()
  with futures.ThreadPoolExecutor(max_workers=THREADS,thread_name_prefix='archive') as ex:
   async def worker(item):
    nonlocal active,peak
    active+=1; peak=max(peak,active)
    try:return await loop.run_in_executor(ex,job,item)
    finally:active-=1
   matches=await asyncio.gather(*(worker(item) for item in jobs))
  return matches,peak
 batches,peak=asyncio.run(dispatch())
 for matches in batches:results.extend(matches)
 results.sort(key=lambda x:(int(x[1]['Попыток'] or 0)>0,-x[0],x[1]['SKU'],x[3]['url']))
 dedup=set();rows=[]
 for score,r,f,p,common,sharedq in results:
  key=(r['SKU'],r['Магазин'],fc.canon(p['url']))
  if key in dedup:continue
  dedup.add(key)
  reason=('Локальный поиск по общим фрагментам названия: '+', '.join(sorted(common))+'; общий признак фасовки: '+str(sorted(sharedq))+'. Архивная подсказка, не совпадение: проверить тип, бренд, модель, состав, размеры, комплектность и живую карточку.')
  rows.append([round(score,2)]+ar.row(r,f,p,reason))
 with OUT.open('w',encoding='utf-8-sig',newline='') as out:
  writer=csv.writer(out);writer.writerow(['рейтинг подсказки']+fc.FIELDS);writer.writerows(rows)
 print(f'Независимых заданий: {submitted}; пик одновременно живых корутин: {peak}; максимум рабочих потоков: {THREADS}; архивных карточек: {sum(map(len,data.values()))}; подсказок: {len(rows)}; пар: {len({(x[1],x[2]) for x in rows})}; секунд: {time.monotonic()-start:.1f}')
if __name__=='__main__':main()
