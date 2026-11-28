#!/usr/bin/env python3
"""Find precise chemical product names + equal, dimensionally checked packaging.
Snapshot leads only; brand, formulation, purpose and card/stock need review.
"""
import collections, csv, re
import find_candidates as fc
from find_rare_candidates import measure
import archive_sources as ar

# Names/active ingredients are deliberately enumerated, never generic colour or material words.
CHEMS=['ордан','сэмпай','раек','топаз','биотлин','медный купорос','железный купорос','зеленая игла','фитоспорин','фитоверм','гуми оми','компостин','аквамикс','кристалон','удобрин','герольд','клещевит','лепидоцид','почин','раннет','провотокс','чистоцвет','корневин','янтарин','биокилл','пиноцид','муравьед','профилактин','актара','агрикола','фертика','флorizel','florizel','биомастер','август','гумат калия','десяточка','азофоска','нитроаммофоска','диаммофоска','карбамид','мочевина','суперфосфат','калимаг','селитра','биогумус','вермикулит','перлит','доломитовая мука','костная мука','рыбная мука','янтарная кислота','фаско','флоровит','флорист','цветочное счастье','бона форте','bona forte','циркон','эпин','оберег','аммиачная селитра','триходерма','триходермин','глиокладин','трихоцин','фитолавин','садовый вар']
# Generic names require an explicit agricultural descriptor in BOTH names.
GENERIC={'август','фаско','биомастер','фертика','флorizel','florizel','агрикола','кристалон','селитра','биогумус','перлит','вермикулит','от вредителей','от болезней','для рассады','для томатов','для орхидей','для хвойных','для газона','от болезней'}
AGRI=re.compile(r'удоб|подкорм|растен|средств|ср\s*во|инсектиц|гербиц|фунгиц|биопрепарат|стимулятор|садов|земл|почв|грунт|рассад|цветоч|цветов|торф|мох|листвен|дерев|компост|огород|культур|урожай|вредител|агро|саженц|навоз|купорос|садов|огур|томато|фунгицид|орхиде|хвойн|газон|биогумус|перлит|вермикулит|селитр|фитоспорин|фитоверм|раннет|корневин|актара',re.I)
def norm(s):
 s=fc.clean(s).replace('ё','е');return re.sub(r'[^a-zа-я0-9]+',' ',s).strip()
PAT={k:re.compile(r'(?<![a-zа-я])'+r'\s+'.join(map(re.escape,k.split()))+r'(?![a-zа-я])') for k in CHEMS}
def identities(s):
 s=norm(s);return {k for k,p in PAT.items() if p.search(s)}
def quantities(s):return {(k,n) for k,n in measure(s) if k in ('mass_g','vol_ml')}
def main():
 queue,fresh,history=ar.source_data();seen=ar.existing(['new_candidates_browser_review.csv','rare_model_candidates.csv','pot_model_candidates.csv']);data=ar.cards()
 index=collections.defaultdict(lambda:collections.defaultdict(list))
 for shop,items in data.items():
  for p in items:
   if not p['url']:continue
   ids=identities(p['name']);quant=quantities(p['name'])
   if not ids or not quant:continue
   for t in ids:index[shop][t].append((p,quant))
 rows=[]
 for r in sorted(queue,key=lambda x:int(x['Попыток'] or 0)>0):
  shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{});name=r['Товар Лемана'] or f.get('Название товара Лемана','');ids=identities(name);q=quantities(name)
  if not ids or not q:continue
  for t in sorted(ids):
   for p,pq in index[shop][t]:
    if t in GENERIC and (not AGRI.search(name) or not AGRI.search(p['name'])):continue
    # A common producer and package size do not turn drainage or soil additives into fertilizer.
    if t in GENERIC and re.search(r'удобр',fc.clean(name)) and not re.search(r'удобр',fc.clean(p['name'])):continue
    if not q&pq:continue
    # Protect against mixing different declared package weights or volumes.
    if any({v for d,v in q if d==dim} and {v for d,v in pq if d==dim} and not ({v for d,v in q if d==dim}&{v for d,v in pq if d==dim}) for dim in ('mass_g','vol_ml')):continue
    key=(r['SKU'],shop,fc.canon(p['url']))
    if key in seen or fc.canon(p['url']) in history[(r['SKU'],shop)]:continue
    # Multiple source ingredients/models in a bundle need a manual decision; never assert equivalence.
    reason='Архивный кандидат по совпадающему названию/линейке «'+t+'» и указанной фасовке '+str(sorted(q&pq))+'. Требуются проверка типа, назначения, действующего вещества, концентрации, производителя, формы, состава, комплектности и живой карточки с наличием; сходство названий не доказывает эквивалентность.'
    rows.append(ar.row(r,f,p,reason));seen.add(key)
 path=fc.ROOT/'results/garden_product_candidates.csv'
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fc.FIELDS);w.writerows(rows)
 print('Строк:',len(rows),'пары:',len({(r[0],r[1]) for r in rows}),'магазины:',dict(collections.Counter(r[1] for r in rows)))
if __name__=='__main__':main()
