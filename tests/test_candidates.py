import csv
import io
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import find_candidates as fc

class CandidateTests(unittest.TestCase):
    def test_parallel_discovery_quantity(self):
        import parallel_discovery as pd
        self.assertNotIn(('vol_ml', 7000.0), pd.quantity('Снегоуборщик 7 л.с.'))
        self.assertIn(('vol_ml', 1000.0), pd.quantity('Масло 1 л, двигатель 7 л.с.'))
        self.assertIn(('mass_g', 2000.0), pd.quantity('Удобрение 2 кг'))

    def test_units_and_url(self):
        self.assertEqual(fc.litres('Лейка 0,5 л'), {0.5})
        self.assertEqual(fc.litres('500 мл'), set())
        self.assertEqual(fc.thickness('Плёнка 150 мкм'), {150.0})
        self.assertEqual(fc.canon('http://www.example.com/p/?utm_source=x&a=1#x'), 'https://example.com/p?a=1')
        self.assertEqual(fc.canon('https://palitra-vl.ru/?mark=00-00118388-old-slug'),
                         fc.canon('https://www.palitra-vl.ru/?mark=00-00118388-new-slug'))
        self.assertNotEqual(fc.canon('https://palitra-vl.ru/?mark=00-00118388-old-slug'),
                            fc.canon('https://palitra-vl.ru/?mark=00-00118389-old-slug'))
        self.assertEqual(fc.canon('https://dns-shop.ru/product/34bd8d0e4f553330/old-slug/'),
                         fc.canon('https://www.dns-shop.ru/product/characteristics/34bd8d0e4f553330/new-slug/'))
        self.assertNotEqual(fc.canon('https://dns-shop.ru/product/34bd8d0e4f553330/old-slug/'),
                            fc.canon('https://dns-shop.ru/product/34bd8d0f4f553330/old-slug/'))
    def test_history_name_recovery_is_conservative(self):
        queue=[{'SKU':'1','Магазин':'DNS','Товар Лемана':'','Ссылка Лемана':''},
               {'SKU':'2','Магазин':'DNS','Товар Лемана':'','Ссылка Лемана':''},
               {'SKU':'3','Магазин':'DNS','Товар Лемана':'','Ссылка Лемана':''}]
        history=[{'SKU':'1','Товар Лемана':'Совпадение','Ссылка Лемана':''},
                 {'SKU':'2','Товар Лемана':'Название A','Ссылка Лемана':''},
                 {'SKU':'2','Товар Лемана':'Название B','Ссылка Лемана':''},
                 {'SKU':'3','Товар Лемана':'История','Ссылка Лемана':''}]
        fresh={('3','DNS'):{'Название товара Лемана':'Свежий источник'}}
        fc.recover_history_names(queue,fresh,history)
        self.assertEqual(fresh[('1','DNS')]['Название товара Лемана'],'Совпадение')
        self.assertEqual(fresh[('1','DNS')]['_provenance'],'history_exact_sku')
        self.assertNotIn(('2','DNS'),fresh)
        self.assertEqual(fresh[('3','DNS')]['Название товара Лемана'],'Свежий источник')

    def test_index_name_recovery_keeps_provenance_and_priority(self):
        sku='89355974'
        queue=[{'SKU':sku,'Магазин':'DNS','Товар Лемана':'','Ссылка Лемана':''},
               {'SKU':sku,'Магазин':'Палитра','Товар Лемана':'','Ссылка Лемана':''}]
        fresh={(sku,'Палитра'):{'Название товара Лемана':'Свежий источник'}}
        fc.recover_history_names(queue,fresh,[])
        self.assertIn('Латина',fresh[(sku,'DNS')]['Название товара Лемана'])
        self.assertEqual(fresh[(sku,'DNS')]['_provenance'],'search_index')
        self.assertIn('lemanapro.ru',fc.name_provenance(fresh[(sku,'DNS')]))
        self.assertEqual(fresh[(sku,'Палитра')]['Название товара Лемана'],'Свежий источник')
        restored={}
        fc.recover_history_names(queue,restored,[{'SKU':sku,'Товар Лемана':'История','Ссылка Лемана':''}])
        self.assertEqual(restored[(sku,'DNS')]['_provenance'],'history_exact_sku')
        self.assertEqual(restored[(sku,'DNS')]['Название товара Лемана'],'История')

    def test_pot_models_and_volume(self):
        import find_pot_candidates as pots
        self.assertEqual(pots.volume('Кашпо Laurel 2,3 л'),{2300})
        self.assertEqual(pots.volume('Кашпо 2300 г'),set())
        self.assertIn('laurel',pots.models('Горшок Лаурель'))
        self.assertIn('laurel',pots.models('Кашпо Laurel'))
        self.assertFalse(pots.pot('Поддон для горшка Дюна 3 л'))

    def test_output_integrity_and_novelty(self):
        path = fc.OUT
        self.assertTrue(path.read_bytes().startswith(b'\xef\xbb\xbf'))
        with zipfile.ZipFile(fc.HANDOFF) as z:
            names=z.namelist()
            queue=list(fc.readzip(z,next(n for n in names if n.startswith('01_'))))
            hist=list(fc.readzip(z,next(n for n in names if n.startswith('02_'))))
            hist += list(fc.readzip(z,next(n for n in names if n.startswith('03_'))))
        allowed={(x['SKU'],x['Магазин']):x for x in queue}
        history={(x['SKU'],x['Магазин'],fc.canon(x.get(field,''))) for x in hist for field in ('Кандидат URL','Конечный URL') if fc.canon(x.get(field,''))}
        seen=set(); was_old=False
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            self.assertEqual(reader.fieldnames,fc.FIELDS)
            for r in reader:
                pair=(r['SKU'],r['магазин']); key=pair+(fc.canon(r['прямая карточка']),)
                self.assertIn(pair,allowed); self.assertNotIn(key,history); self.assertNotIn(key,seen);seen.add(key)
                self.assertIn(r['вердикт'],{'Отклонить','Проверить в браузере'})
                self.assertTrue(r['исходное название']);self.assertTrue(r['прямая карточка'])
                is_old=int(allowed[pair]['Попыток'] or 0)>0
                if was_old:self.assertTrue(is_old)
                was_old|=is_old
        self.assertTrue(seen)

    def test_new_size_discrepancies(self):
        with (ROOT/'results/dimensioned_garden_candidates.csv').open(encoding='utf-8-sig', newline='') as f:
            rows=list(csv.DictReader(f))
        chains=[r for r in rows if r['SKU'] in ('89372625','18825975')]
        self.assertTrue(chains)
        self.assertTrue(all(r['вердикт']=='Отклонить' and 'звеньев' in r['конкретная причина'] for r in chains))
        film=[r for r in rows if r['SKU']=='89471803']
        self.assertTrue(any(r['вердикт']=='Отклонить' for r in film))
        # Other same-size archive URLs are already in history under older slugs;
        # they must not be reintroduced just to force a review example.

    def test_packaging_and_decision_rules(self):
        import find_packaging_discrepancies as pack
        import audit_decisions as audit
        self.assertEqual(pack.mismatch('Фитолавин 20 мл', 'Фитолавин 10 мл'), ('vol_ml',20,10))
        self.assertIsNone(pack.mismatch('5 мл', '5 г'))
        self.assertIsNone(pack.mismatch('5 мл 20 г', '10 мл'))
        self.assertIsNone(pack.mismatch('5 л', '5000 мл'))
        row={'SKU':'10733806','исходное название':'МУФТА НР/НР 1/2',
             'название кандидата':'Муфта 1/2 х 3/4 в/в', 'вердикт':'Проверить в браузере',
             'конкретная причина':''}
        audit.apply(row)
        self.assertEqual(row['вердикт'],'Отклонить')
        self.assertIn('резьба',row['конкретная причина'])
        row['вердикт']='Отклонить';row['конкретная причина']='Ручной отказ'
        audit.apply(row)
        self.assertEqual(row['конкретная причина'],'Ручной отказ')

    def test_combined_coverage(self):
        import collections
        with zipfile.ZipFile(fc.HANDOFF) as z:
            queue=list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('01_'))))
            old=list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('02_'))))
            old+=list(fc.readzip(z,next(n for n in z.namelist() if n.startswith('03_'))))
        allowed={(r['SKU'],r['Магазин']):r for r in queue}
        hist={(r['SKU'],r['Магазин'],fc.canon(r.get(k,''))) for r in old for k in ('Кандидат URL','Конечный URL') if fc.canon(r.get(k,''))}
        seen=set(); counts=collections.Counter(); was_old=False
        with (ROOT/'results/combined_results.csv').open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                pair=(r['SKU'],r['магазин']); key=pair+(fc.canon(r['прямая карточка']),)
                self.assertIn(pair,allowed);self.assertNotIn(key,hist);self.assertNotIn(key,seen)
                seen.add(key);counts[pair]+=1
                self.assertIn(r['вердикт'],{'Отклонить','Подтвердить','Проверить в браузере'})
                is_old=int(allowed[pair]['Попыток'] or 0)>0
                if was_old:self.assertTrue(is_old)
                was_old |= is_old
        with (ROOT/'results/queue_coverage.csv').open(encoding='utf-8-sig',newline='') as f:
            coverage=list(csv.DictReader(f))
        self.assertEqual(len(coverage),len(queue))
        self.assertEqual({(r['SKU'],r['магазин']) for r in coverage},set(allowed))
        for r in coverage:
            self.assertEqual(int(r['строк кандидатов']),counts[(r['SKU'],r['магазин'])])

if __name__ == '__main__': unittest.main()
