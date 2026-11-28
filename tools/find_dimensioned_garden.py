#!/usr/bin/env python3
"""Find dimensioned garden hardware leads; no automated confirmations."""
import collections,csv,re
import find_candidates as fc
import archive_sources as ar

# Anchor type at start to avoid matching mere mentions of parts or other goods.
RULES=[
 ('тройник',r'тройник\w*'),('коннектор',r'(?:коннектор|соединител)\w*'),('муфта',r'муфт\w*'),('адаптер',r'адаптер\w*'),('переходник',r'переходник\w*'),('штуцер',r'штуц\w*'),('насадка',r'насадк\w*'),('заглушка',r'заглушк\w*'),('наконечник',r'након\w*'),('дождеватель',r'(?:дождевател|разбрызгивател)\w*'),('разветвитель',r'разветвител\w*'),('кассета',r'кассет\w*'),('цепь',r'цеп[ьи]\w*'),('шина',r'шин[аы]\w*'),('распылитель',r'распылител\w*'),('секатор',r'секатор\w*'),('грабли',r'грабл\w*'),('лопата',r'лопат\w*'),('вилы',r'вил[ыа]\w*'),('опрыскиватель',r'опрыскиват\w*'),('лента бордюрная',r'лент\w*\s+бордюр\w*'),('сетка',r'сетк\w*'),('пленка',r'пленк\w*'),('шланг',r'шланг\w*'),('леска',r'леск\w*'),('ящик балконный',r'(?:ящик\s+балкон\w*|балкон\w*\s+ящик\w*)'),('поддон',r'поддон\w*'),('дуга',r'дуг[аи]\w*'),('пистолет поливочный',r'пистолет\w*'),('кран поливочный',r'кран\w*'),('фитинг',r'фитинг\w*')]
PATS=[(k,re.compile(r'^(?:(?:лц|по)\s+)?'+v+r'(?:\b|(?=\d))')) for k,v in RULES]
def kind(s):
 s=fc.clean(s)
 for k,p in PATS:
  if p.search(s):return k
 return ''
def nums(s):
 s=fc.clean(s).replace(',','.').replace('х','x')
 # Decimal and fraction tokens; require boundaries to avoid fragments from alphanumeric codes.
 return {x for x in re.findall(r'(?<![\da-zа-я])(\d+\s*/\s*\d+|\d+(?:\.\d+)?)(?![\d])',s) if x not in {'0','1'}}
def main():
 queue,fresh,history=ar.source_data();seen=ar.existing(['new_candidates_browser_review.csv','rare_model_candidates.csv','pot_model_candidates.csv','garden_product_candidates.csv']);data=ar.cards()
 index=collections.defaultdict(lambda:collections.defaultdict(list))
 for shop,items in data.items():
  for p in items:
   if not p['url']:continue
   k=kind(p['name']);n=nums(p['name'])
   if k and len(n)>=2:index[shop][k].append((p,n))
 rows=[]
 for r in sorted(queue,key=lambda x:int(x['Попыток'] or 0)>0):
  shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{});name=r['Товар Лемана'] or f.get('Название товара Лемана','');k=kind(name);n=nums(name)
  if not k or len(n)<2:continue
  candidates=[]
  for p,pn in index[shop].get(k,()):
   shared=n&pn
   if len(shared)<2:continue
   if fc.is_component(name)!=fc.is_component(p['name']):continue
   if k=='сетка' and (re.search(r'кладоч|штукатур|сварн|москит|строительн',fc.clean(p['name'])) or re.search(r'кладоч|штукатур|сварн|москит|строительн',fc.clean(name))):continue
   key=(r['SKU'],shop,fc.canon(p['url']))
   if key in seen or fc.canon(p['url']) in history[(r['SKU'],shop)]:continue
   score=len(shared)/(len(n|pn));candidates.append((score,p['url'],p,shared))
  for score,url,p,shared in sorted(candidates,key=lambda x:(-x[0],x[1]))[:6]:
   key=(r['SKU'],shop,fc.canon(url))
   if key in seen:continue
   seen.add(key)
   reason='Предварительный архивный отбор по типу «'+k+'» и общим числам '+', '.join(sorted(shared))+'. Числа без сверки единиц не доказывают параметры: проверить материал, назначение, габариты, резьбу, конструкцию, комплектность, бренд/модель и актуальную карточку; возможны несовпадения.'
   verdict='Проверить в браузере'
   # Specific, explicit discrepancies visible in the two archived titles.
   if r['SKU']=='89372625':
    m=re.search(r'3/8\s*[-–]\s*(\d+)',fc.clean(p['name']))
    if m and int(m.group(1))!=62:
     verdict='Отклонить';reason='В исходном названии LP62 (62 звена), а в названии архивной цепи указано '+m.group(1)+'; необходимое число звеньев отличается. Живая карточка не проверена.'
   if r['SKU']=='18825975':
    m=re.search(r'0[.,]325\s*[-–]\s*(\d+)',fc.clean(p['name']))
    if m and int(m.group(1))!=76:
     verdict='Отклонить';reason='В исходном названии 76 звеньев, а в названии архивной цепи указано '+m.group(1)+'; необходимое число звеньев отличается. Живая карточка не проверена.'
   if r['SKU']=='89471803':
    m=re.search(r'3\s*[xх]\s*(\d+)\s*м',fc.clean(p['name']))
    if m and int(m.group(1))!=10:
     verdict='Отклонить';reason='Исходная плёнка 3×10 м; в названии архивного товара 3×'+m.group(1)+' м. Размер полотна отличается; живая карточка не проверена.'
   rows.append(ar.row(r,f,p,reason,verdict))
 path=fc.ROOT/'results/dimensioned_garden_candidates.csv'
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fc.FIELDS);w.writerows(rows)
 print('Строк:',len(rows),'пары:',len({(r[0],r[1]) for r in rows}),'магазины:',dict(collections.Counter(r[1] for r in rows)))
if __name__=='__main__':main()
