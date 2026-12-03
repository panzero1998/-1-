"""Юнит-тесты ключевых правил разбора карточек (разделы 6 и 8 промта).

Запуск: python -m pytest tests -q   (или python tests/test_extract.py)
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from crawler.config import DomainConfig  # noqa: E402
from crawler.extract import extract  # noqa: E402
from crawler.util import normalize_url, parse_availability, parse_price, url_hash  # noqa: E402


def dc(domain="example.ru", patterns=None, excludes=None, structured="jsonld", selectors=None):
    cfg = DomainConfig(
        domain=domain,
        base_url=f"https://{domain}",
        product_patterns=patterns or [r"^https://example\.ru/p/[a-z0-9-]+$"],
        exclude_patterns=excludes or [],
        structured_data=structured,
        selectors=selectors or {},
    )
    cfg.compile_patterns()
    return cfg


class TestUrlNormalisation(unittest.TestCase):
    def test_removes_tracking_and_fragment(self):
        self.assertEqual(
            normalize_url("https://Example.ru/p/a/?utm_source=x&b=2#top"),
            "https://example.ru/p/a?b=2",
        )

    def test_strips_trailing_slash(self):
        self.assertEqual(normalize_url("https://example.ru/p/a/"), "https://example.ru/p/a")

    def test_hash_is_stable_for_duplicates(self):
        a = url_hash("https://example.ru/p/a/?utm_medium=mail")
        b = url_hash("https://example.ru/p/a")
        self.assertEqual(a, b)


class TestPriceParsing(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(parse_price("1 234 ₽"), 1234.0)
        self.assertEqual(parse_price("1 234,50 руб."), 1234.5)
        self.assertEqual(parse_price("1234.50"), 1234.5)
        self.assertEqual(parse_price("12,50"), 12.5)
        self.assertEqual(parse_price("1,234"), 1234.0)

    def test_garbage(self):
        self.assertIsNone(parse_price("по запросу"))
        self.assertIsNone(parse_price(None))


class TestAvailability(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual(parse_availability("https://schema.org/InStock"), "InStock")
        self.assertEqual(parse_availability("http://schema.org/OutOfStock"), "OutOfStock")
        self.assertEqual(parse_availability("PreOrder"), "OutOfStock")


JSONLD_PRODUCT = {
    "@context": "https://schema.org",
    "@type": "Product",
    "name": "Обои бежевые PALITRA PL71502-12",
    "sku": "PL71502-12",
    "mpn": "PL71502",
    "brand": {"@type": "Brand", "name": "PALITRA"},
    "category": "Обои / Бежевые",
    "image": "https://oboi-palitra.ru/img/a.jpg",
    "offers": {
        "@type": "Offer",
        "price": "3450",
        "priceCurrency": "RUB",
        "availability": "https://schema.org/InStock",
    },
    "additionalProperty": [
        {"@type": "PropertyValue", "name": "Ширина, м", "value": "1.06"},
        {"@type": "PropertyValue", "name": "Длина, м", "value": "10.05"},
    ],
}


def page(body: str) -> str:
    return f"<html><head><script type='application/ld+json'>{json.dumps(JSONLD_PRODUCT)}</script></head><body>{body}</body></html>"


class TestExtraction(unittest.TestCase):
    def test_jsonld_is_primary_source(self):
        html = page("<h1>Обои</h1><div class='price-rec'>999 ₽</div>")
        ex = extract(html, "https://example.ru/p/obo-1", dc())
        self.assertTrue(ex.is_product)
        self.assertEqual(ex.source, "jsonld")
        self.assertEqual(ex.price, 3450.0)
        self.assertEqual(ex.availability, "InStock")
        self.assertEqual(ex.brand, "PALITRA")
        self.assertEqual(ex.seller_article, "PL71502-12")
        self.assertEqual(ex.attributes.get("Ширина, м"), "1.06")

    def test_reviews_page_is_not_a_product(self):
        html = page("<h1>Отзывы</h1>")
        ex = extract(html, "https://example.ru/p/obo-1/reviews", dc())
        self.assertFalse(ex.is_product)
        self.assertEqual(ex.page_type, "review")
        self.assertIsNone(ex.price)

    def test_price_sanity_filter(self):
        data = dict(JSONLD_PRODUCT)
        data["offers"] = {"@type": "Offer", "price": "1", "priceCurrency": "RUB",
                          "availability": "https://schema.org/InStock"}
        html = f"<html><head><script type='application/ld+json'>{json.dumps(data)}</script></head><body><h1>x</h1></body></html>"
        ex = extract(html, "https://example.ru/p/a", dc())
        self.assertIsNone(ex.price)
        self.assertEqual(ex.availability, "OutOfStock")

    def test_markers_require_article(self):
        html = ("<html><body><h1>Карточка</h1>"
                "<div class='price'>1 500 ₽</div><div class='stock'>В наличии</div>"
                "</body></html>")
        ex = extract(html, "https://example.ru/p/a", dc(structured="text"))
        self.assertFalse(ex.is_product)  # нет артикула -> не товар

    def test_markers_with_article_are_product(self):
        html = ("<html><body><h1>Карточка</h1>"
                "<div class='price'>1 500 ₽</div><div class='stock'>В наличии</div>"
                "<div class='sku'>Артикул: 12345</div>"
                "</body></html>")
        ex = extract(html, "https://example.ru/p/a", dc(structured="text"))
        self.assertTrue(ex.is_product)

    def test_url_pattern_must_match(self):
        html = page("<h1>Обои</h1>")
        ex = extract(html, "https://example.ru/catalog/other", dc())
        self.assertFalse(ex.is_product)


if __name__ == "__main__":
    unittest.main()
