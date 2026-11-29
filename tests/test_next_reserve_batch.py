import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import next_reserve_batch as batch


class ReserveBatchReportTests(unittest.TestCase):
    def test_claims_legacy_unnumbered_tables(self):
        report = """
| SKU | Магазин | Название товара |
|-----|---------|-----------------|
| 10738738 | DNS | Штуцер 25 мм |
| 11080544 | Зеленый остров | Полольник |

В прозе есть другой SKU 99999999, который не должен считаться проверенным.
"""
        skus, pairs = batch.parse_report_claims(report)
        self.assertEqual(skus, {'10738738', '11080544'})
        self.assertEqual(pairs, {
            ('10738738', 'DNS'),
            ('11080544', 'Зелёный остров'),
        })

    def test_claims_numbered_tables_and_multi_sku_cells(self):
        report = """
| № | SKU | Магазин | Исходное название |
|---:|-----|---------|-------------------|
| 1 | 10737989 | Технодром | Наконечник |
| 2 | 11080819 / 11082208 | DNS | Садовый инструмент |
"""
        skus, pairs = batch.parse_report_claims(report)
        self.assertEqual(skus, {'10737989', '11080819', '11082208'})
        self.assertEqual(pairs, {
            ('10737989', 'Технодром'),
            ('11080819', 'DNS'),
            ('11082208', 'DNS'),
        })

    def test_finishing_one_shop_does_not_drop_other_pairs_for_same_sku(self):
        queue = [
            {'SKU': '18875569', 'магазин': 'DNS'},
            {'SKU': '18875569', 'магазин': 'Зелёный остров'},
            {'SKU': '18875569', 'магазин': 'Палитра'},
        ]
        reserve = batch.remaining_pairs(queue, {('18875569', 'DNS')})
        self.assertEqual(
            [(row['SKU'], row['магазин']) for row in reserve],
            [('18875569', 'Зелёный остров'), ('18875569', 'Палитра')],
        )


if __name__ == '__main__':
    unittest.main()
