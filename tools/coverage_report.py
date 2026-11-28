#!/usr/bin/env python3
"""Produce a full-queue coverage ledger; no candidate is not proof of absence."""
import collections, csv, zipfile
import find_candidates as fc

def main():
 with zipfile.ZipFile(fc.HANDOFF) as z:
  queue=list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('01_'))))
  history=list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('02_'))))+list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('03_'))))
 fresh={}
 with fc.FRESH.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):fresh[(r['SKU Лемана'],r['Конкурент'])]=r
 fc.recover_history_names(queue,fresh,history)
 counts=collections.Counter();verdicts=collections.defaultdict(collections.Counter)
 with (fc.ROOT/'results/combined_results.csv').open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   k=(r['SKU'],r['магазин']);counts[k]+=1;verdicts[k][r['вердикт']]+=1
 path=fc.ROOT/'results/queue_coverage.csv'
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['SKU','магазин','исходное название','исходная ссылка','попыток в исходной истории','поддерживаемый тип в автоматическом поиске','источник названия','строк кандидатов','подтверждено','отклонено','на проверку','состояние и ограничение'])
  for r in queue:
   k=(r['SKU'],r['Магазин']);x=fresh.get(k,{});name=r['Товар Лемана'] or x.get('Название товара Лемана','');url=r['Ссылка Лемана'] or x.get('Ссылка Лемана',''); typ=fc.primary_type(name)
   if not name:status='Нет однозначного исходного названия в очереди, свежей таблице или истории по SKU; поиск невозможен без восстановления источника.'
   elif counts[k]:status='Найдены предварительные кандидаты; охват неполный, актуальность и совпадение требуют проверки.'
   elif not typ:status='Тип не распознан ограниченным автоматическим фильтром; отсутствие кандидатов не означает отсутствия совпадений.'
   else:status='Ограниченный поиск не дал кандидатов; это не означает отсутствия совпадений.'
   origin='очередь' if r['Товар Лемана'] else ('индекс: '+x.get('_source_url','') if x.get('_provenance')=='search_index' else ('история по SKU' if x.get('_provenance')=='history_exact_sku' else ('свежая таблица по паре' if name else 'нет')))
   w.writerow([*k,name,url,r['Попыток'],typ,origin,counts[k],verdicts[k]['Подтвердить'],verdicts[k]['Отклонить'],verdicts[k]['Проверить в браузере'],status])
 print('Строк очереди:',len(queue),'пары с кандидатами:',len(counts),'остальные:',len(queue)-len(counts))
if __name__=='__main__':main()
