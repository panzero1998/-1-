#!/usr/bin/env python3
"""Find same-type garden hardware using exact, alphanumeric model references."""
import collections,csv,re
import find_candidates as fc
import archive_sources as ar
from find_dimensioned_garden import kind

EXTRA=[('свеча',r'свеч[аи]\w*'),('сопло',r'сопл\w*'),('штанга',r'штанг\w*'),('насос',r'насос\w*'),('пила',r'(?:бензопил|электропил|пил)\w*'),('триммер',r'триммер\w*'),('газонокосилка',r'газонокосил\w*'),('точилка',r'точил\w*'),('решетка',r'решетк\w*'),('колесо',r'колес\w*'),('блок',r'блок\w*'),('воздуходувка',r'воздуходув\w*'),('щетка',r'щетк\w*'),('колун',r'колун\w*'),('топор',r'топор\w*'),('плоскорез',r'плоскорез\w*'),('мангал',r'мангал\w*'),('бур',r'бур\w*')]
def family(s):
 k=kind(s)
 if k:return k
 s=fc.clean(s)
 for name,pat in EXTRA:
  if re.match(r'^(?:(?:лц|по)\s+)?'+pat+r'\b',s):return name
 return ''
def codes(s):
 s=fc.clean(s).replace('ё','е')
 found=set()
 # Exact word-boundary codes with both letters and digits, allowing separator only inside a code.
 for t in re.findall(r'(?<![а-яa-z0-9])[a-zа-я][a-zа-я0-9-]{2,20}\d[a-zа-я0-9-]*(?![а-яa-z0-9])',s):
  x=t.replace('-','')
  if len(x)<4 or len(re.findall(r'\d',x))<2:continue
  if re.match(r'^(?:d|н|h|l)\d+$',x):continue
  if re.fullmatch(r'[а-я]+\d+',x) and not re.match(r'^(?:св|нпд|дн|пт|пп|кв|мкл|ман)\d+',x):continue
  found.add(x)
 return found

def main():
 queue,fresh,history=ar.source_data();seen=ar.existing(['new_candidates_browser_review.csv','rare_model_candidates.csv','pot_model_candidates.csv','garden_product_candidates.csv','dimensioned_garden_candidates.csv']);data=ar.cards()
 index=collections.defaultdict(lambda:collections.defaultdict(list))
 for shop,items in data.items():
  for p in items:
   if not p['url'] or not family(p['name']):continue
   for c in codes(p['name']):index[shop][c].append(p)
 rows=[]
 for r in sorted(queue,key=lambda x:int(x['Попыток'] or 0)>0):
  shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{});name=r['Товар Лемана'] or f.get('Название товара Лемана','');fam=family(name)
  if not fam or 'makita' in fc.clean(name) or 'макита' in fc.clean(name):continue
  for code in sorted(codes(name)):
   for p in index[shop][code]:
    if family(p['name'])!=fam or fc.is_component(name)!=fc.is_component(p['name']):continue
    key=(r['SKU'],shop,fc.canon(p['url']))
    if key in seen or fc.canon(p['url']) in history[(r['SKU'],shop)]:continue
    seen.add(key)
    reason='Одинаковый тип товара и буквенно-цифровое обозначение «'+code+'» в архивных названиях; это не подтверждение. Проверить бренд, назначение, полную модель, комплектацию, размеры и актуальное наличие на живой карточке.'
    rows.append(ar.row(r,f,p,reason))
 with (fc.ROOT/'results/model_code_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fc.FIELDS);w.writerows(rows)
 print('Строк:',len(rows),'пары:',len({(r[0],r[1]) for r in rows}),'магазины:',dict(collections.Counter(r[1] for r in rows)))
if __name__=='__main__':main()
