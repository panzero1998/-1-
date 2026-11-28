#!/usr/bin/env python3
"""Supplementary search by uncommon name/model terms and dimensioned package size.
All outputs are leads only, never product confirmations.
"""
import collections, csv, io, json, math, re, zipfile
from pathlib import Path
import find_candidates as fc

OUT=fc.ROOT/'results'/'rare_model_candidates.csv'
COMMON={'садовый','садовая','садовые','садовых','пластик','пластиковый','пластиковая','пластиковое','переходная','средство','удобрение','органическое','органоминеральное','универсальный','универсальная','коричневый','терракотовый','графитовый','фисташковый','оранжевый','белоснежный','прозрачный','распылитель','растений','растения','комнатных','набор','качество','упаковка','внутренняя','наружная','штуцер','полипропилен','алюминиевый','металлический','лейка','горшок','кашпо','зелёный','зеленый','поливочный','черенком','лопата','садовая','мусора','графит','серый','сетка','пленка','хозяйственный','растение','черный','пластмассовый','рассеивателем','антибактериальное'}
def terms(s):
 s=fc.clean(s)
 # Break up Latin dimension notation and Cyrillic word-number boundaries.
 s=re.sub(r'(?<=[а-я])d(?=\d)', ' ', s)
 s=re.sub(r'(?<=[а-яa-z])(?=\d)|(?<=\d)(?=[а-яa-z])',' ',s)
 return {x for x in re.findall(r'[а-яa-z]{5,}',s) if x not in COMMON}
def measure(s):
 s=fc.clean(s)
 result=set()
 for m in re.finditer(r'(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(кг|мл|л|гр|г|шт)(?![а-яa-z])',s):
  v=float(m.group(1).replace(',','.'));u=m.group(2)
  if u=='кг':result.add(('mass_g',round(v*1000,4)))
  elif u in ('г','гр'):result.add(('mass_g',v))
  elif u=='л':result.add(('vol_ml',round(v*1000,4)))
  elif u=='мл':result.add(('vol_ml',v))
  elif u=='шт':result.add(('count',v))
 return result

def main():
 with zipfile.ZipFile(fc.HANDOFF) as z:
  ns=z.namelist();queue=list(fc.readzip(z,next(n for n in ns if n.startswith('01_')))); old=list(fc.readzip(z,next(n for n in ns if n.startswith('02_'))))+list(fc.readzip(z,next(n for n in ns if n.startswith('03_'))))
 history=collections.defaultdict(set)
 for r in old:
  for k in ('Кандидат URL','Конечный URL'):
   u=fc.canon(r.get(k,''))
   if u:history[(r['SKU'],r['Магазин'])].add(u)
 fresh={}
 with fc.FRESH.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):fresh[(r['SKU Лемана'],r['Конкурент'])]=r
 fc.recover_history_names(queue,fresh,old)
 seen=set()
 with fc.OUT.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):seen.add((r['SKU'],r['магазин'],fc.canon(r['прямая карточка'])))
 data=collections.defaultdict(list);idx=collections.defaultdict(lambda:collections.defaultdict(set))
 def add(shop,p):
  p['terms']=terms(p['name']);p['measure']=measure(p['name'])
  if not p['terms'] or not p['measure'] or not p['url']:return
  i=len(data[shop]);data[shop].append(p)
  for t in p['terms']:idx[shop][t].add(i)
 with zipfile.ZipFile(fc.MAPS) as z:
  ns=z.namelist(); p=next(n for n in ns if n.endswith('palitra_products_full_union.csv'))
  for r in fc.readzip(z,p):
   add('Палитра',dict(name=r['name'],url=r['url'],article=r['mpn_raw'] or r['internal_id'],brand=r['brand_guess'],params=r['specs_extracted_json'],stock='архив: in_stock='+r['in_stock']+'; остаток='+r['stock_total'],price=r['price'],category=r['category_path'],status='архив is_active_card='+r['is_active_card']+'; card_crawled='+r['card_crawled']+'; HTTP неизвестен',evidence=('Название: '+r['name']+'; описание: '+r['description']+'; параметры: '+r['specs_extracted_json'])[:1200],source=p+'; дата карточки не указана'))
  p=next(n for n in ns if n.endswith('tehnodrom_products_vladivostok.csv'))
  for r in fc.readzip(z,p):
   add('Технодром',dict(name=r['name'],url=r['url'],article=r['product_code_1c'],brand=('архив, бренд: '+r['brand_raw']+'; модель, извлечённая алгоритмом (не проверена): '+r['mpn_extracted']).strip(),params=r['specs_extracted_json'],stock='архив: in_stock='+r['in_stock']+'; остаток='+r['stock_total_vl'],price=r['price_rub'],category=r['category_breadcrumb'],status='архив; HTTP неизвестен',evidence='Название: '+r['name']+'; параметры: '+r['specs_extracted_json'],source=p+'; дата карточки не указана'))
  p=next(n for n in ns if n.endswith('zo_product_cards.jsonl'))
  for line in z.open(p):
   r=json.loads(line)
   add('Зелёный остров',dict(name=fc.strv(r.get('title')),url=fc.strv(r.get('final_url')),article=fc.strv(r.get('article')),brand='',params='',stock=fc.strv(r.get('stock_text'))[:500],price=fc.strv(r.get('price_snapshot')),category=fc.strv(r.get('category_snapshot'))[:500],status='архив status='+fc.strv(r.get('status'))+'; HTTP неизвестен',evidence=fc.strv(r.get('evidence'))[:1200],source=p+'; наблюдение '+fc.strv(r.get('observed_at'))))
  p=next(n for n in ns if n.endswith('dns_priced_cards.csv'))
  for r in fc.readzip(z,p):
   add('DNS',dict(name=r['name'],url=r['url'],article=r['pid'],brand='',params='',stock='не указано',price=r['price_rub'],category=r['category'],status='архив; HTTP неизвестен',evidence='Название: '+r['name'],source=p+'; обновлено '+r['updated']))
 rows=[]
 for r in sorted(queue,key=lambda x:int(x['Попыток'] or 0)>0):
  shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{});name=r['Товар Лемана'] or f.get('Название товара Лемана','');url=r['Ссылка Лемана'] or f.get('Ссылка Лемана','');t=terms(name);m=measure(name)
  if not t or not m:continue
  counts=collections.Counter()
  for term in t:
   ids=idx[shop].get(term,())
   if len(ids)<=100:
    for i in ids:counts[i]+=1
  scored=[]
  for i,n in counts.items():
   p=data[shop][i]; common=t & p['terms']; 
   if not m.intersection(p['measure']):continue
   # When both names provide the same dimension, require agreement in that dimension.
   if any({v for d,v in m if d==dim} and {v for d,v in p['measure'] if d==dim} and not ({v for d,v in m if d==dim}&{v for d,v in p['measure'] if d==dim}) for dim in ('mass_g','vol_ml','count')):continue
   at,bt=fc.primary_type(name),fc.primary_type(p['name'])
   if not at or at!=bt:continue
   if at=='грунт' and any(re.search(r'грунтовк|эмал|краск',fc.clean(v)) for v in (name,p['name'])):continue
   if at=='садовая сетка' and re.search(r'кладочн|штукатурн|сварн',fc.clean(p['name'])):continue
   if fc.is_component(name)!=fc.is_component(p['name']):continue
   if at in {'кашпо','горшок'} and not fc.litres(name).intersection(fc.litres(p['name'])):continue
   rarity=sum(1/math.sqrt(max(len(idx[shop][term]),1)) for term in common);score=rarity+0.3*len(common)
   key=(r['SKU'],shop,fc.canon(p['url']))
   if key in seen or fc.canon(p['url']) in history[(r['SKU'],shop)]:continue
   # Blacklist short/super-common references; rely on a specific 5+ letter term.
   if not common:continue
   primary_stem=at[:5]
   if not any(not x.startswith(primary_stem) for x in common):continue
   scored.append((score,p['url'],p,common))
  scored.sort(key=lambda x:(-x[0],x[1]))
  for _,u,p,common in scored[:8]:
   key=(r['SKU'],shop,fc.canon(u))
   if key in seen:continue
   seen.add(key)
   reason='Предварительный поиск по редкому слову и совпадающей указанной размерности фасовки: '+', '.join(sorted(common))+'. Это не подтверждение: сверить тип, модель, назначение, состав, комплектность, все параметры и актуальное наличие.'
   if not r['Товар Лемана']:
    reason+=(' Название восстановлено из истории по точному SKU (однозначное значение); карточка Лемана не открывалась.' if f.get('_provenance')=='history_exact_sku' else ' Название и URL дополнены по точной паре SKU×магазин из свежей таблицы; исходная карточка не открывалась.')
   rows.append([r['SKU'],shop,name,url,p['name'],u,'',p['status'],p['article'],p['brand'],p['params'],p['stock'],p['price'],p['category'],'Проверить в браузере',reason,p['evidence'],p['source']])
 with OUT.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fc.FIELDS);w.writerows(rows)
 print(json.dumps({'rows':len(rows),'pairs':len({(r[0],r[1]) for r in rows}),'stores':dict(collections.Counter(r[1] for r in rows))},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
