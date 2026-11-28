#!/usr/bin/env python3
"""Generate conservative, unverified candidate leads from the supplied archived snapshots.
No network is used, and snapshot evidence is never treated as live verification.
"""
import csv, io, json, re, zipfile, collections, datetime
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
DRIVE = ROOT / 'google_drive'
HANDOFF = DRIVE / 'LEMANA_ARENA_HANDOFF_2026-11-28.zip'
MAPS = DRIVE / 'САД.zip'
FRESH = DRIVE / 'LEMANA_ARENA_SOURCE_LOOKUP_FRESH_2026-11-28.csv'
OUT = ROOT / 'results' / 'new_candidates_browser_review.csv'
FIELDS = ['SKU','магазин','исходное название','исходная ссылка','название кандидата','прямая карточка','конечный URL','HTTP/статус страницы','артикул','бренд/модель','важные параметры с единицами','наличие','цена','категория','вердикт','конкретная причина','цитаты/поля карточки как доказательство','источник и дата']
# Explicit product types; matching is restricted to identical type families.
TYPES = {
 'грунт': r'\bгрунт\w*', 'хомут': r'\bхомут\w*', 'садовая химия': r'\b(?:фитоспорин|фитоверм|бордоск\w*|(?:био)?фунгицид\w*|инсектицид\w*)', 'масло': r'\bмасл\w*', 'рассада кассеты': r'\bкассет\w*', 'семена': r'\bсемен\w*', 'бак': r'\bбак\w*', 'мешки': r'\bмешк\w*', 'ящик': r'\bящик\w*', 'ручка': r'\bручк\w*', 'леска': r'\bлеск\w*', 'пистолет': r'\bпистолет\w*', 'поддон': r'\bподдон\w*',
 'лейка': r'\bле[йи]к\w*', 'опрыскиватель': r'\bопрыскиват\w*',
 'секатор': r'\bсекатор\w*', 'грабли': r'\bграбл\w*', 'лопата': r'\bлопат\w*',
 'тяпка': r'\b(?:тяпк|мотыжк)\w*', 'полольник': r'\bполольник\w*',
 'шланг': r'\bшланг\w*', 'насос': r'\bнасос\w*', 'триммер': r'\bтриммер\w*',
 'газонокосилка': r'\bгазонокосилк\w*', 'пила': r'\b(?:бензопил|электропил|цепн\w*\s+пил)\w*',
 'цепь': r'\bцеп[ьи]\w*', 'удобрение': r'\b(?:удобрен\w*|подкормк\w*)',
 'кашпо': r'\bкашпо\b', 'горшок': r'\bгорш\w*', 'спанбонд': r'\bспанбонд\w*',
 'пленка': r'\bпл[её]нк\w*', 'побелка': r'\bпобелк\w*', 'садовый вар': r'\bвар\b',
 'топор': r'\bтопор\w*', 'колун': r'\bколун\w*', 'сажалка': r'\bсажалк\w*',
 'рыхлитель': r'\bрыхлител\w*', 'садовые ножницы': r'\bножниц\w*',
 'коннектор': r'\bконнектор\w*', 'распылитель': r'\bраспылител\w*',
 'укрывной материал': r'\bукрывн\w*', 'садовая сетка': r'\bсетк\w*',
 'штуцер': r'\bштуц\w*', 'муфта': r'\bмуфт\w*',
}
RX = {k:re.compile(v,re.I) for k,v in TYPES.items()}
STOP = {'садов','для','шт','набор','пласт','металл','металлический','ручной','ручная','садовая','садовый','садовые','растений','растение','универсальный','пластиковый','пластиковая','комплект','воды','с','без','см','мм','кг','мл','цвет','черный','белый','зеленый','Россия','упаковка'}
STOP.update({'поддон','цветочный','цветочная','кашпо','горшок','коричневый','серый','терракотовый','графит','графитовый','белое','белоснежный','подвесной','подвесное','керамический','керамическое','круглый','овальный','цветов','цветы','растение','светлый','темный','пластик','пластиковое','вставка','вставкой','блюдце','блюдцем','литр','декоративный'})
STOP = {x.lower()[:5] for x in STOP}

def clean(s): return (s or '').lower().replace('ё','е')
def tokens(s):
 return {x[:5] if len(x)>5 and x.isalpha() else x for x in re.findall(r'[a-zа-я]+|\d+(?:[.,]\d+)?',clean(s)) if len(x)>=3 and x[:5] not in STOP and not x.isdigit()}
def nums(s): return set(re.findall(r'(?<!\w)\d+(?:[.,]\d+)?(?:\s*(?:кг|гр|г|л|мл|мм|см|м|вт|в|шт))?',clean(s)))
def litres(s):
 return {float(x.replace(',', '.')) for x in re.findall(r'(?<![\d.,])(\d+(?:[.,]\d+)?)\s*л(?![а-яa-z])', clean(s))}
def thickness(s):
 return {float(x.replace(',', '.')) for x in re.findall(r'(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(?:мкм|мк)(?![а-яa-z])', clean(s))}
def is_component(s):
 return bool(re.search(r'\b(?:поддон|мембран|запчаст|запасн|аксессуар|ручк[аи]|чехол|крышк|фильтр|искусственн\w*\s+цвет|цветок\s+искусственн|адаптер|насадк|леск[аи]|катушк|лезви|шин[аи]\b|нож\b|переходник)',clean(s)))
def typ(s): return {k for k,rx in RX.items() if rx.search(clean(s))}
def primary_type(s):
 hits=[(m.start(), k) for k,rx in RX.items() if (m:=rx.search(clean(s)))]
 return min(hits)[1] if hits else ''
def canon(u):
 try:
  p=urlsplit((u or '').strip()); host=p.netloc.lower().removeprefix('www.'); path=p.path.rstrip('/'); pairs=parse_qsl(p.query,keep_blank_values=True)
  # Both shops can change the descriptive slug while retaining a product ID.
  # Only collapse explicitly recognized product paths/IDs, never unrelated pages.
  if host=='dns-shop.ru':
   m=re.fullmatch(r'/product/(?:characteristics/|opinion/|communicator/)?([0-9a-f]{16})(?:/[^/]*)?(?:/(?:characteristics|opinion|communicator))?',path,re.I)
   if m:return 'https://dns-shop.ru/product/'+m.group(1).lower()
  if host=='palitra-vl.ru':
   mark=next((v for k,v in pairs if k.lower()=='mark'),'')
   m=re.match(r'^((?:00-)?\d{8}|f\d{7})(?:-|$)',mark,re.I)
   if m:return 'https://palitra-vl.ru?mark='+m.group(1).lower()
  q=urlencode(sorted((k,v) for k,v in pairs if k.lower() not in {'utm_source','utm_medium','utm_campaign','utm_term','utm_content','yclid','gclid','fbclid'})); return urlunsplit(('https',host,path,q,'')) if host else ''
 except ValueError:return ''
def readzip(z,n):return csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8-sig',newline=''))
def strv(x):return '' if x is None else str(x)
def recover_history_names(queue, fresh, history):
 # Fill only a missing pair name, using an unambiguous exact SKU from the supplied journal.
 by_name=collections.defaultdict(set); by_url=collections.defaultdict(set)
 for row in history + queue:
  sku=row.get('SKU',''); name=row.get('Товар Лемана','').strip(); url=row.get('Ссылка Лемана','').strip()
  if name:by_name[sku].add(name)
  if url and sku in url:by_url[sku].add(url)
 for row in queue:
  key=(row['SKU'],row['Магазин']); current=fresh.get(key,{})
  if row['Товар Лемана'] or current.get('Название товара Лемана') or len(by_name[row['SKU']])!=1:continue
  result=dict(current);result['Название товара Лемана']=next(iter(by_name[row['SKU']]))
  if not result.get('Ссылка Лемана') and len(by_url[row['SKU']])==1:result['Ссылка Лемана']=next(iter(by_url[row['SKU']]))
  result['_provenance']='history_exact_sku';fresh[key]=result
 # Search snippets are explicitly lower priority than supplied queue/fresh/history.
 index_path=ROOT/'results/indexed_source_names.json'
 if index_path.exists():
  indexed=json.loads(index_path.read_text(encoding='utf-8'))
  for row in queue:
   key=(row['SKU'],row['Магазин']); current=fresh.get(key,{})
   x=indexed.get(row['SKU'])
   if row['Товар Лемана'] or current.get('Название товара Лемана') or not x:continue
   result=dict(current);result['Название товара Лемана']=x['name']
   result['_provenance']='search_index';result['_source_url']=x['source'];fresh[key]=result
 return fresh

def name_provenance(f):
 if f.get('_provenance')=='history_exact_sku':return 'Название восстановлено из истории по точному SKU (однозначное значение).'
 if f.get('_provenance')=='search_index':return 'Название восстановлено по точному SKU из поискового индекса: '+f['_source_url']+'.'
 return 'Название дополнено из свежей таблицы по точной паре SKU×магазин.'

def main():
 with zipfile.ZipFile(HANDOFF) as h:
  names=h.namelist(); queue=list(readzip(h,next(n for n in names if n.startswith('01_')))); hist=list(readzip(h,next(n for n in names if n.startswith('02_')))); old=list(readzip(h,next(n for n in names if n.startswith('03_'))))
 fresh={}
 with FRESH.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f): fresh[(r['SKU Лемана'],r['Конкурент'])]=r
 recover_history_names(queue,fresh,hist+old)
 history=collections.defaultdict(set)
 for r in hist+old:
  for key in ('Кандидат URL','Конечный URL'):
   u=canon(r.get(key,''))
   if u:history[(r['SKU'],r['Магазин'])].add(u)
 for r in queue:
  for u in re.findall(r'https?://[^\s;|]+',r['Исторические URL (не повторять)']):history[(r['SKU'],r['Магазин'])].add(canon(u))
 needed=collections.defaultdict(set)
 for r in queue:
  f=fresh.get((r['SKU'],r['Магазин']),{}); name=r['Товар Лемана'] or f.get('Название товара Лемана','');needed[r['Магазин']].update(typ(name))
 products=collections.defaultdict(list); inverted=collections.defaultdict(lambda:collections.defaultdict(set))
 def add(shop,item):
  name=item['name']; t=typ(name)&needed[shop]
  if not t or not item['url'] or not name:return
  item['types']=t;item['tokens']=tokens(name);item['numbers']=nums(name)
  if not item['tokens']:return
  i=len(products[shop]); products[shop].append(item)
  for token in item['tokens']:inverted[shop][token].add(i)
 with zipfile.ZipFile(MAPS) as z:
  names=z.namelist()
  p=next(n for n in names if n.endswith('palitra_products_full_union.csv'))
  for r in readzip(z,p):
   add('Палитра',dict(name=r['name'],url=r['url'],article=r['mpn_raw'] or r['internal_id'],brand=r['brand_guess'],params=r['specs_extracted_json'],stock=('снимок: in_stock='+r['in_stock']+'; stock_total='+r['stock_total']),price=r['price'],category=r['category_path'],status='снимок: is_active_card='+r['is_active_card']+'; card_crawled='+r['card_crawled']+'; HTTP не указан',evidence=('Название: '+r['name']+'; описание: '+r['description']+'; параметры: '+r['specs_extracted_json'])[:1200],source=p+' (дата карточки в CSV не указана)'))
  p=next(n for n in names if n.endswith('tehnodrom_products_vladivostok.csv'))
  for r in readzip(z,p):
   add('Технодром',dict(name=r['name'],url=r['url'],article=r['product_code_1c'],brand=('архив, бренд: '+r['brand_raw']+'; модель, извлечённая алгоритмом (не проверена): '+r['mpn_extracted']).strip(),params=r['specs_extracted_json'],stock='снимок: in_stock='+r['in_stock']+'; Владивосток='+r['stock_total_vl'],price=r['price_rub'],category=r['category_breadcrumb'],status='снимок каталога; HTTP не указан',evidence=('Название: '+r['name']+'; параметры: '+r['specs_extracted_json'])[:1200],source=p+' (дата карточки в CSV не указана)'))
  p=next(n for n in names if n.endswith('zo_product_cards.jsonl'))
  for line in z.open(p):
   r=json.loads(line); add('Зелёный остров',dict(name=strv(r.get('title')),url=strv(r.get('final_url')),article=strv(r.get('article')),brand='',params='',stock=strv(r.get('stock_text'))[:500],price=strv(r.get('price_snapshot')),category=strv(r.get('category_snapshot'))[:500],status='снимок: '+strv(r.get('status'))+'; HTTP только если указан в доказательствах',evidence=strv(r.get('evidence'))[:1400],source=p+'; наблюдение: '+strv(r.get('observed_at'))))
  p=next(n for n in names if n.endswith('dns_priced_cards.csv'))
  for r in readzip(z,p):
   add('DNS',dict(name=r['name'],url=r['url'],article=r['pid'],brand='',params='',stock='в снимке не указано',price=r['price_rub'],category=r['category'],status='снимок каталога; HTTP не указан',evidence='Название: '+r['name']+'; цена: '+r['price_rub']+' руб.; город: '+r['city'],source=p+'; обновлено: '+r['updated']))
 results=[]; missing=0; eligible=0
 for r in sorted(queue, key=lambda row: int(row['Попыток'] or 0) > 0):
  shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{}); name=r['Товар Лемана'] or f.get('Название товара Лемана',''); sourceurl=r['Ссылка Лемана'] or f.get('Ссылка Лемана','')
  if not name:missing+=1;continue
  ts=typ(name); tok=tokens(name)
  if not ts or not tok:continue
  eligible+=1; ids=collections.Counter()
  for token in tok:
   for i in inverted[shop].get(token,()):ids[i]+=1
  selected=[]
  for i,shared in ids.items():
   p=products[shop][i]
   if primary_type(name) != primary_type(p['name']):continue
   # A descriptive reference to another product is not its primary product.
   if primary_type(name) in {'ручка','леска','пистолет','поддон'} and not re.match(r'^\s*'+RX[primary_type(name)].pattern,p['name'],re.I):continue
   if primary_type(name)=='садовая сетка' and re.search(r'кладочн|штукатурн|сварн',clean(p['name'])):continue
   if is_component(name) != is_component(p['name']):continue
   # Pots require an identifiable shared model and the same explicit litre capacity.
   if ts.intersection({'кашпо','горшок'}):
    if not litres(name) or not litres(p['name']) or not litres(name).intersection(litres(p['name'])):continue
   common=tok&p['tokens']; informative=common-{k[:5] for k in ts}
   # Require an additional shared distinctive term; type alone is not identity.
   if not informative or len(common)<2:continue
   if len(informative)<2 and not (nums(name)&p['numbers']):continue
   if canon(p['url']) in history[(r['SKU'],shop)]:continue
   # A model or name match outranks generic similarity; this is NOT a match decision.
   ratio=2*len(common)/(len(tok)+len(p['tokens'])); score=ratio+0.08*len(common)+0.08*len(nums(name)&p['numbers'])
   if ratio<0.35:continue
   selected.append((score,p['url'],p))
  selected.sort(key=lambda v:(-v[0],v[1])); seen=set()
  for score,url,p in selected[:50]:
   key=canon(url)
   if key in seen:continue
   seen.add(key)
   reason='Предварительный поиск по типу и общим словам; совпадение не доказано. Сверить назначение, бренд/модель, размеры, комплектность и другие ключевые параметры, затем открыть карточку и проверить актуальное наличие.'
   if not r['Товар Лемана']:
    reason+=' '+name_provenance(f)+' Исходная карточка не проверена.'
   verdict='Проверить в браузере'
   if primary_type(name)=='лейка' and len(litres(name))==len(litres(p['name']))==1 and litres(name)!=litres(p['name']):
    verdict='Отклонить'; reason='В названиях снимка указан разный объём лейки: '+str(next(iter(litres(name))))+' л и '+str(next(iter(litres(p['name']))))+' л. Карточка и актуальность не проверялись.'
   if primary_type(name)=='пленка' and len(thickness(name))==len(thickness(p['name']))==1 and thickness(name)!=thickness(p['name']):
    verdict='Отклонить'; reason='В названиях снимка указана разная толщина плёнки: '+str(next(iter(thickness(name))))+' и '+str(next(iter(thickness(p['name']))))+' мкм. Карточка и актуальность не проверялись.'
   results.append([r['SKU'],shop,name,sourceurl,p['name'],url,'',p['status'],p['article'],p['brand'],p['params'],p['stock'],p['price'],p['category'],verdict,reason,p['evidence'],p['source']])
   if len(seen)>=10:break
 OUT.parent.mkdir(exist_ok=True)
 with OUT.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(FIELDS);w.writerows(results)
 print(json.dumps({'queue_pairs':len(queue),'missing_source_names':missing,'pairs_with_supported_type':eligible,'indexed_products':{k:len(v) for k,v in products.items()},'candidates':len(results),'pairs_with_candidates':len({(x[0],x[1]) for x in results}),'by_store':dict(collections.Counter(x[1] for x in results))},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
