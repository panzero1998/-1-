"""Read supplied source queue, historical URLs, and named competitor snapshot cards."""
import collections, csv, json, re, zipfile
import find_candidates as fc

def source_data():
 with zipfile.ZipFile(fc.HANDOFF) as z:
  ns=z.namelist(); queue=list(fc.readzip(z,next(n for n in ns if n.startswith('01_')))); history=list(fc.readzip(z,next(n for n in ns if n.startswith('02_'))))+list(fc.readzip(z,next(n for n in ns if n.startswith('03_'))))
 fresh={}
 with fc.FRESH.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):fresh[(r['SKU Лемана'],r['Конкурент'])]=r
 fc.recover_history_names(queue,fresh,history)
 old=collections.defaultdict(set)
 for r in history:
  for k in ('Кандидат URL','Конечный URL'):
   if u:=fc.canon(r.get(k,'')): old[(r['SKU'],r['Магазин'])].add(u)
 for r in queue:
  for u in re.findall(r'https?://[^\s;|]+',r['Исторические URL (не повторять)']):old[(r['SKU'],r['Магазин'])].add(fc.canon(u))
 return queue,fresh,old

def existing(files):
 keys=set()
 for p in files:
  with (fc.ROOT/'results'/p).open(encoding='utf-8-sig',newline='') as f:
   keys.update((r['SKU'],r['магазин'],fc.canon(r['прямая карточка'])) for r in csv.DictReader(f))
 return keys

def cards():
 data=collections.defaultdict(list)
 with zipfile.ZipFile(fc.MAPS) as z:
  ns=z.namelist();p=next(n for n in ns if n.endswith('palitra_products_full_union.csv'))
  for r in fc.readzip(z,p):
   data['Палитра'].append(dict(name=r['name'],url=r['url'],article=r['mpn_raw'] or r['internal_id'],brand=r['brand_guess'],params=r['specs_extracted_json'],stock='архив: in_stock='+r['in_stock']+'; остаток='+r['stock_total'],price=r['price'],category=r['category_path'],status='архив is_active_card='+r['is_active_card']+'; card_crawled='+r['card_crawled']+'; HTTP неизвестен',evidence=('Название: '+r['name']+'; описание: '+r['description']+'; параметры: '+r['specs_extracted_json'])[:1200],source=p+'; дата карточки не указана'))
  p=next(n for n in ns if n.endswith('tehnodrom_products_vladivostok.csv'))
  for r in fc.readzip(z,p):
   data['Технодром'].append(dict(name=r['name'],url=r['url'],article=r['product_code_1c'],brand=r['brand_raw'],params=r['specs_extracted_json'],stock='архив: in_stock='+r['in_stock']+'; Владивосток='+r['stock_total_vl'],price=r['price_rub'],category=r['category_breadcrumb'],status='архив; HTTP неизвестен',evidence=('Название: '+r['name']+'; параметры: '+r['specs_extracted_json'])[:1200],source=p+'; дата карточки не указана'))
  p=next(n for n in ns if n.endswith('zo_product_cards.jsonl'))
  for line in z.open(p):
   r=json.loads(line)
   data['Зелёный остров'].append(dict(name=fc.strv(r.get('title')),url=fc.strv(r.get('final_url')),article=fc.strv(r.get('article')),brand='',params='',stock=fc.strv(r.get('stock_text'))[:500],price=fc.strv(r.get('price_snapshot')),category=fc.strv(r.get('category_snapshot'))[:500],status='архив status='+fc.strv(r.get('status'))+'; HTTP неизвестен',evidence=fc.strv(r.get('evidence'))[:1200],source=p+'; наблюдение '+fc.strv(r.get('observed_at'))))
  p=next(n for n in ns if n.endswith('dns_priced_cards.csv'))
  for r in fc.readzip(z,p):
   data['DNS'].append(dict(name=r['name'],url=r['url'],article=r['pid'],brand='',params='',stock='не указано',price=r['price_rub'],category=r['category'],status='архив; HTTP неизвестен',evidence='Название: '+r['name'],source=p+'; обновлено '+r['updated']))
 return data

def row(r,f,p,reason,verdict='Проверить в браузере'):
 name=r['Товар Лемана'] or f.get('Название товара Лемана','');url=r['Ссылка Лемана'] or f.get('Ссылка Лемана','')
 if not r['Товар Лемана']:
  reason+=(' Название восстановлено из истории по точному SKU (однозначное значение).' if f.get('_provenance')=='history_exact_sku' else ' Название дополнено из свежей таблицы по точной паре SKU×магазин.')+' Исходная карточка не открывалась.'
 return [r['SKU'],r['Магазин'],name,url,p['name'],p['url'],'',p['status'],p['article'],p['brand'],p['params'],p['stock'],p['price'],p['category'],verdict,reason,p['evidence'],p['source']]
