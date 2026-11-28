#!/usr/bin/env python3
"""Find newly indexed same-name plant products with incompatible package dimensions.
An archived candidate is not a live offer. No confirmations are produced.
"""
import collections, csv
import archive_sources as ar
import find_candidates as fc
import find_garden_products as gp

FILES=['new_candidates_browser_review.csv','rare_model_candidates.csv','pot_model_candidates.csv',
       'garden_product_candidates.csv','dimensioned_garden_candidates.csv','model_code_candidates.csv',
       'live_search_candidates.csv']
# These are specific product/ingredient designations, not manufacturer names.
PRODUCTS=set(gp.CHEMS)-gp.GENERIC-{'август','топаз'}
# Topaz can also be a colour/pot name; all products require agricultural context in both titles.
PRODUCTS.add('топаз')

def packaging(s):
    values=gp.quantities(s)
    return {d: {v for dim,v in values if dim==d} for d in ('mass_g','vol_ml')}

def mismatch(a,b):
    """Return discrepancy only for one unambiguous quantity in the same dimension."""
    a,b=packaging(a),packaging(b)
    # A simultaneous mass and volume may denote dilution, concentrate or net weight.
    if sum(bool(x) for x in a.values())!=1 or sum(bool(x) for x in b.values())!=1:return None
    for dim in ('mass_g','vol_ml'):
        if len(a[dim])==len(b[dim])==1:
            x,y=next(iter(a[dim])),next(iter(b[dim]))
            if x!=y:return dim,x,y
    return None

def main():
    queue,fresh,history=ar.source_data();seen=ar.existing(FILES);cards=ar.cards()
    index=collections.defaultdict(lambda:collections.defaultdict(list))
    for shop,items in cards.items():
        for p in items:
            if not p['url'] or not gp.AGRI.search(p['name']):continue
            for word in gp.identities(p['name']) & PRODUCTS:index[shop][word].append(p)
    rows=[]
    for r in sorted(queue,key=lambda x:int(x['Попыток'] or 0)>0):
        shop=r['Магазин'];f=fresh.get((r['SKU'],shop),{});name=r['Товар Лемана'] or f.get('Название товара Лемана','')
        for word in sorted(gp.identities(name)&PRODUCTS):
            if word == 'топаз' and not gp.AGRI.search(name):continue
            for p in index[shop][word]:
                key=(r['SKU'],shop,fc.canon(p['url']))
                if key in seen or key[2] in history[(r['SKU'],shop)]:continue
                diff=mismatch(name,p['name'])
                if not diff:continue
                dim,x,y=diff;unit='г' if dim=='mass_g' else 'мл'
                reason=f'Общее обозначение «{word}», но в исходном названии {x:g} {unit}, в архивном названии кандидата {y:g} {unit}: разные фасовки. Состав и актуальность карточки не подтверждены.'
                rows.append(ar.row(r,f,p,reason,'Отклонить'));seen.add(key)
    path=fc.ROOT/'results/packaging_discrepancies.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(fc.FIELDS);w.writerows(rows)
    print('Строк:',len(rows),'пар:',len({(r[0],r[1]) for r in rows}))
if __name__=='__main__':main()
