#!/usr/bin/env python3
"""Supplemental pot search by model name and dimensionally correct volume."""
import collections, csv, json, re, zipfile
import find_candidates as fc
from find_rare_candidates import measure

OUT=fc.ROOT/'results'/'pot_model_candidates.csv'
STOP=set('горшок кашпо цветочный цветочная для цветов цветы цветков пласт пластик пластиковый пластмассовый подвесной подвесное подвесн подвес поддон поддоном серая серый серое сер серебристый графит графитовый бел белая белый белое золотой терракот терра терракотовый кор коричневый коричневая крем кремовый кремовая фисташ фисташковый оранжевый бежевый бежевое беж цветочный цветоч зеленый сирень розовый миска цв растение растений декоративный вставкой автополивом прозрачный прозрачное орхидей орхидея оливковый италия'.split())
ALIASES={'лаурель':'laurel','розмари':'rosemary'}
def models(s):
 s=fc.clean(s);s=re.sub(r'(?<=[а-я])d(?=\d)',' ',s);s=re.sub(r'(?<=[а-яa-z])(?=\d)|(?<=\d)(?=[а-яa-z])',' ',s)
 return {ALIASES.get(x,x) for x in re.findall(r'[a-zа-я]{4,}',s) if x not in STOP}
def volume(s): return {n for dim,n in measure(s) if dim=='vol_ml'}
def pot(s): return bool(re.match(r'^\s*(горш\w*|кашпо)(?:\W|$)',fc.clean(s)))
def main():
 with zipfile.ZipFile(fc.HANDOFF) as z:
  ns=z.namelist();queue=list(fc.readzip(z,next(n for n in ns if n.startswith('01_'))));history=list(fc.readzip(z,next(n for n in ns if n.startswith('02_'))))+list(fc.readzip(z,next(n for n in ns if n.startswith('03_'))))
 old=collections.defaultdict(set)
 for r in history:
  for k in ['Кандидат URL','Конечный URL']:
   if u:=fc.canon(r.get(k,'')):old[(r['SKU'],r['Магазин'])].add(u)
 fresh={}
 with fc.FRESH.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):fresh[(r['SKU Лемана'],r['Конкурент'])]=r
 fc.recover_history_names(queue,fresh,history)
 seen=set()
 for path in [fc.OUT,fc.ROOT/'results'/'rare_model_candidates.csv']:
  with path.open(encoding='utf-8-sig',newline='') as f:
   for r in csv.DictReader(f):seen.add((r['SKU'],r['магазин'],fc.canon(r['прямая карточка'])))
 products=collections.defaultdict(list)
 def add(shop,p):
  if pot(p['name']) and volume(p['name']):products[shop].append((p,models(p['name']),volume(p['name'])))
 with zipfile.ZipFile(fc.MAPS) as z:
  ns=z.namelist();p=next(n for n in ns if n.endswith('palitra_products_full_union.csv'))
  for r in fc.readzip(z,p):
   add('Палитра',dict(name=r['name'],url=r['url'],article=r['internal_id'],brand='архив, предположение: '+r['brand_guess'],params=r['specs_extracted_json'],stock='архив: in_stock='+r['in_stock']+'; остаток='+r['stock_total'],price=r['price'],category=r['category_path'],evidence=('Название: '+r['name']+'; описание: '+r['description'])[:1000],source=p+'; дата карточки не указана'))
  p=next(n for n in ns if n.endswith('tehnodrom_products_vladivostok.csv'))
  for r in fc.readzip(z,p):
   add('Технодром',dict(name=r['name'],url=r['url'],article=r['product_code_1c'],brand='архив, бренд: '+r['brand_raw'],params=r['specs_extracted_json'],stock='архив: in_stock='+r['in_stock']+'; остаток='+r['stock_total_vl'],price=r['price_rub'],category=r['category_breadcrumb'],evidence='Название: '+r['name']+'; параметры: '+r['specs_extracted_json'],source=p+'; дата карточки не указана'))
  p=next(n for n in ns if n.endswith('zo_product_cards.jsonl'))
  for line in z.open(p):
   r=json.loads(line)
   add('Зелёный остров',dict(name=fc.strv(r.get('title')),url=fc.strv(r.get('final_url')),article=fc.strv(r.get('article')),brand='',params='',stock=fc.strv(r.get('stock_text'))[:500],price=fc.strv(r.get('price_snapshot')),category=fc.strv(r.get('category_snapshot'))[:500],evidence=fc.strv(r.get('evidence'))[:1200],source=p+'; наблюдение '+fc.strv(r.get('observed_at'))))
 rows=[]
 for r in sorted(queue,key=lambda x:int(x['Попыток'] or 0)>0):
  shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{});name=r['Товар Лемана'] or f.get('Название товара Лемана','');src=r['Ссылка Лемана'] or f.get('Ссылка Лемана','');v=volume(name);m=models(name)
  if not pot(name) or not v or not m:continue
  for p,pm,pv in products.get(shop,()):
   shared=m&pm;url=p['url'];key=(r['SKU'],shop,fc.canon(url))
   if not shared or not v&pv or not url or key in seen or fc.canon(url) in old[(r['SKU'],shop)]:continue
   seen.add(key)
   reason='Общее слово модели: '+', '.join(sorted(shared))+'; в названиях есть одинаковый объём. Это предварительный отбор: уточнить точную модель и производителя, оттенок, размер, комплектацию, доступность и живую карточку.'
   if not r['Товар Лемана']:
    reason+=(' Название восстановлено из истории по точному SKU (однозначное значение); исходная карточка не открывалась.' if f.get('_provenance')=='history_exact_sku' else ' Исходное название дополнено из свежей таблицы по SKU×магазин; исходная карточка не открывалась.')
   rows.append([r['SKU'],shop,name,src,p['name'],url,'','снимок каталога; HTTP неизвестен',p['article'],p['brand'],p['params'],p['stock'],p['price'],p['category'],'Проверить в браузере',reason,p['evidence'],p['source']])
 with OUT.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fc.FIELDS);w.writerows(rows)
 print('Кандидатов:',len(rows),'пар:',len({(r[0],r[1]) for r in rows}))
if __name__=='__main__':main()
