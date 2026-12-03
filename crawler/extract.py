"""Извлечение данных товарной карточки.

Порядок источников (раздел 6 промта):
  1. JSON-LD `@type=Product`   — источник №1
  2. schema.org microdata      — источник №2
  3. точечные CSS-селекторы основного блока карточки — источник №3
  4. текстовый fallback        — только для доменов без разметки

Жёсткие правила (раздел 6/8 промта):
  * цена берётся ТОЛЬКО из основного блока карточки; общий селектор
    вида `[class*='price']` запрещён (он собирает цены рекомендаций);
  * страницы-отзывы (`/reviews`) исключаются ДО парсинга — в них тоже
    лежит валидный JSON-LD Product;
  * sanity-фильтр: price < 10 → цены нет (price=NULL, availability=OutOfStock);
  * наличие: InStock → InStock, всё остальное → OutOfStock;
  * товар = URL по паттерну И (JSON-LD Product ИЛИ h1 + блок цены/наличия + артикул).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, Tag

from .util import clean_text, parse_availability, parse_price

PRODUCT_TYPES = {"Product", "ProductGroup", "IndividualProduct", "ProductModel"}

# Контейнеры с «похожими/рекомендуемыми» — их цены нельзя брать как цену карточки.
RECOMMEND_RE = re.compile(
    r"recommend|recomend|similar|related|also[-_]?buy|popular|hit|banner|cross[-_]?sell|"
    r"up[-_]?sell|carousel|slider|wishlist|favorite|favourite|compare|recent|viewed|"
    r"teaser|also[-_]?see|permitted|prodlist|products-list|itemlist",
    re.I,
)
PRICE_TEXT_RE = re.compile(r"(\d[\d\s ]{0,12}(?:[.,]\d{1,2})?)\s*(?:₽|руб(?:\.|ля|лей)?|р\.)", re.I)

# Глобальные исключения: страницы отзывов содержат валидный JSON-LD Product,
# но товарами не являются (раздел 6, п. 7 промта).
GLOBAL_EXCLUDE_PATTERNS = [
    re.compile(r"(?:^|/)reviews?(?:/|$)", re.I),
    re.compile(r"(?:^|/)review/(?:$|[^/]+/)", re.I),
    re.compile(r"(?:^|/)otzyv\w*(?:/|$)", re.I),
    re.compile(r"(?:^|/)comments?(?:/|$)", re.I),
]

# Артикул/наличие в видимом тексте — для сайтов без разметки.
ARTICLE_TEXT_RE = re.compile(
    r"(?:артикул|код\s+товара|код\s+изделия|sku|mpn|арт\.)\s*[№:#]?\s*([A-Za-zА-Яа-я0-9._/\-]{2,40})",
    re.I,
)
IN_STOCK_RE = re.compile(r"в\s+наличии|есть\s+в\s+наличии|доступен|в\s+складе", re.I)
OUT_STOCK_RE = re.compile(r"нет\s+в\s+наличии|под\s+заказ|закончил|распродан|под\s+заказом", re.I)


@dataclass
class Extraction:
    """Результат разбора одной страницы."""

    is_product: bool = False
    page_type: str = "other"
    source: str | None = None
    title: str | None = None
    brand: str | None = None
    manufacturer_article: str | None = None
    seller_article: str | None = None
    model: str | None = None
    barcode: str | None = None
    price: float | None = None
    currency: str | None = None
    availability: str | None = None
    category: str | None = None
    subcategory: str | None = None
    category_path: str | None = None
    description: str | None = None
    image_url: str | None = None
    canonical_url: str | None = None
    attributes: dict[str, str] = field(default_factory=dict)
    notes: str | None = None

    def merge(self, other: "Extraction", source: str) -> None:
        """Дополняет пустые поля данными из следующего источника."""
        self.source = self.source or source
        for field_name in (
            "title", "brand", "manufacturer_article", "seller_article", "model",
            "barcode", "currency", "availability", "category", "subcategory",
            "category_path", "description", "image_url", "canonical_url",
        ):
            if getattr(self, field_name) in (None, "") and getattr(other, field_name) not in (None, ""):
                setattr(self, field_name, getattr(other, field_name))
        if self.price is None and other.price is not None:
            self.price = other.price
        for key, value in other.attributes.items():
            self.attributes.setdefault(key, value)


# --------------------------------------------------------------------------- JSON-LD

def _iter_ld(value):
    if isinstance(value, list):
        for item in value:
            yield from _iter_ld(item)
    elif isinstance(value, dict):
        yield value
        for key in ("@graph", "mainEntity", "itemListElement"):
            if key in value:
                yield from _iter_ld(value[key])


def jsonld_nodes(soup: BeautifulSoup) -> list[dict]:
    """Достаёт и разбирает все <script type="application/ld+json">."""
    nodes: list[dict] = []
    for tag in soup.find_all("script", attrs={"type": re.compile(r"ld\+json", re.I)}):
        raw = tag.string or tag.get_text() or ""
        raw = raw.strip()
        if not raw:
            continue
        data = None
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            cleaned = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
            cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
            try:
                data = json.loads(cleaned)
            except json.JSONDecodeError:
                continue
        nodes.extend(_iter_ld(data))
    return nodes


def _types(node: dict) -> set[str]:
    raw = node.get("@type") or node.get("type") or ""
    if isinstance(raw, str):
        return {t.strip() for t in raw.split(",")}
    if isinstance(raw, list):
        return {str(t).strip() for t in raw}
    return set()


def find_product_node(nodes: list[dict]) -> dict | None:
    for node in nodes:
        types = {t.rsplit("/", 1)[-1] for t in _types(node)}
        if types & PRODUCT_TYPES:
            return node
    return None


def _ld_image(value) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, list) and value:
        return _ld_image(value[0])
    if isinstance(value, dict):
        return value.get("url") or value.get("contentUrl")
    return None


def _ld_name(value) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get("name")
    if isinstance(value, list) and value:
        return _ld_name(value[0])
    return None


def from_jsonld(node: dict) -> Extraction:
    """Достаёт поля из узла JSON-LD Product."""
    out = Extraction(source="jsonld")
    out.title = clean_text(node.get("name"), 500)
    out.description = clean_text(node.get("description"), 4000)
    out.image_url = _ld_image(node.get("image"))
    out.seller_article = clean_text(node.get("sku"), 100)
    out.manufacturer_article = clean_text(node.get("mpn"), 100)
    out.model = clean_text(node.get("model"), 100)
    for key in ("gtin", "gtin13", "gtin12", "gtin14", "barcode"):
        if node.get(key):
            out.barcode = clean_text(node.get(key), 100)
            break
    brand = node.get("brand")
    if isinstance(brand, dict):
        out.brand = clean_text(brand.get("name"), 200)
    elif isinstance(brand, list) and brand:
        out.brand = _ld_name(brand)
    elif isinstance(brand, str):
        out.brand = clean_text(brand, 200)
    category = node.get("category")
    if isinstance(category, list) and category:
        category = _ld_name(category)
    if isinstance(category, str):
        category_text = clean_text(category, 300)
        # некоторые сайты кладут в category название товара — это не категория
        if category_text and out.title:
            title_low = out.title.strip().lower()
            cat_low = category_text.strip().lower()
            code = title_low.split()[-1] if title_low else ""
            if cat_low == title_low or (len(code) >= 4 and code in cat_low):
                category_text = None
        if category_text:
            out.category = category_text
            if "/" in out.category:
                parts = [p.strip() for p in out.category.split("/") if p.strip()]
                if parts:
                    out.category = parts[-1]
                    out.category_path = " / ".join(parts)
                    out.subcategory = parts[-2] if len(parts) > 1 else None
    # offers
    offers = node.get("offers")
    if isinstance(offers, dict):
        offers = [offers]
    if isinstance(offers, list):
        for offer in offers:
            if not isinstance(offer, dict):
                continue
            if out.price is None:
                for key in ("price", "lowPrice"):
                    if offer.get(key) is not None:
                        out.price = parse_price(offer.get(key))
                        break
                if out.price is None and isinstance(offer.get("priceSpecification"), dict):
                    out.price = parse_price(offer["priceSpecification"].get("price"))
            if out.currency is None:
                out.currency = clean_text(offer.get("priceCurrency"), 10)
            if out.availability is None:
                out.availability = parse_availability(offer.get("availability"))
    # дополнительные свойства
    props = node.get("additionalProperty")
    if isinstance(props, dict):
        props = [props]
    if isinstance(props, list):
        for prop in props:
            if not isinstance(prop, dict):
                continue
            name = clean_text(prop.get("name"), 200)
            value = prop.get("value")
            if isinstance(value, dict):
                value = value.get("name") or value.get("value")
            value = clean_text(value, 1000)
            if name and value:
                out.attributes.setdefault(name, value)
    return out


# --------------------------------------------------------------------------- microdata

def from_microdata(soup: BeautifulSoup) -> Extraction:
    """Извлекает карточку из schema.org microdata (itemprop)."""
    out = Extraction(source="microdata")
    scope = None
    for sel in ('[itemtype*="schema.org/Product"]', '[itemtype*="schema.org/product"]'):
        scope = soup.select_one(sel)
        if scope is not None:
            break
    if scope is None:
        return out

    def prop(name: str) -> str | None:
        node = scope.select_one(f'[itemprop="{name}"]')
        if node is None:
            return None
        if node.name in ("meta", "link"):
            return node.get("content") or node.get("href")
        if node.name == "img":
            return node.get("src") or node.get("data-src")
        value = node.get("content") or node.get_text(" ", strip=True)
        return clean_text(value, 1000)

    out.title = clean_text(prop("name"), 500)
    out.description = clean_text(prop("description"), 4000)
    out.seller_article = clean_text(prop("sku"), 100)
    out.manufacturer_article = clean_text(prop("mpn"), 100)
    out.model = clean_text(prop("model"), 100)
    out.barcode = clean_text(prop("gtin13") or prop("gtin") or prop("gtin12"), 100)
    out.brand = clean_text(prop("brand"), 200)
    category = clean_text(prop("category"), 300)
    if category:
        parts = [p.strip() for p in category.replace(" / ", "/").split("/") if p.strip()]
        if parts:
            out.category = parts[-1]
            out.category_path = " / ".join(parts)
            out.subcategory = parts[-2] if len(parts) > 1 else None
    out.image_url = prop("image")
    price_raw = prop("price")
    if price_raw is None:
        node = scope.select_one('[itemprop="price"]')
        if node is not None:
            price_raw = node.get("content") or node.get_text(" ", strip=True)
    if price_raw is not None:
        out.price = parse_price(price_raw)
        out.currency = clean_text(prop("priceCurrency"), 10) or "RUB"
    avail = scope.select_one('[itemprop="availability"]')
    if avail is not None:
        raw = avail.get("content") or avail.get("href") or avail.get_text(" ", strip=True)
        out.availability = parse_availability(raw)
    return out


# --------------------------------------------------------------------------- CSS

def _text_of(node) -> str | None:
    if node is None:
        return None
    if isinstance(node, Tag):
        if node.name in ("meta", "link"):
            return node.get("content") or node.get("href")
        if node.name == "img":
            return node.get("src") or node.get("data-src")
        return clean_text(node.get_text(" ", strip=True), 4000)
    return clean_text(node, 4000)


def from_css(soup: BeautifulSoup, selectors: dict) -> Extraction:
    """Точечные селекторы основного блока карточки (раздел 7)."""
    out = Extraction(source="css")
    if not selectors:
        return out

    def pick(key: str) -> str | None:
        sel = selectors.get(key)
        if not sel:
            return None
        node = soup.select_one(sel)
        return _text_of(node)

    out.title = clean_text(pick("title"), 500)
    out.description = clean_text(pick("description"), 4000)
    out.brand = clean_text(pick("brand"), 200)
    out.manufacturer_article = clean_text(pick("manufacturer_article"), 100)
    out.seller_article = clean_text(pick("article"), 100)
    out.model = clean_text(pick("model"), 100)
    out.barcode = clean_text(pick("barcode"), 100)
    out.category = clean_text(pick("category"), 300)
    out.image_url = pick("image")
    price_raw = pick("price")
    if price_raw is not None:
        out.price = parse_price(price_raw)
    out.availability = parse_availability(pick("availability"))
    out.canonical_url = pick("canonical")

    attr_sel = selectors.get("attributes")
    if attr_sel:
        for row in soup.select(attr_sel):
            name, value = _split_spec(row.get_text(" ", strip=True))
            if name and value:
                out.attributes.setdefault(name, value)
    # парные селекторы: имя и значение лежат рядом, разделителя нет
    for pair in selectors.get("attribute_pairs", []) or []:
        try:
            name_sel, value_sel = pair[0], pair[1]
        except (TypeError, IndexError):
            continue
        names = soup.select(name_sel)
        values = soup.select(value_sel)
        for name_node, value_node in zip(names, values):
            name = clean_text(name_node.get_text(" ", strip=True), 200)
            value = clean_text(value_node.get_text(" ", strip=True), 1000)
            if name and value:
                out.attributes.setdefault(name, value)
    return out


def _split_spec(text: str) -> tuple[str | None, str | None]:
    """Делит строку характеристики на имя и значение."""
    if not text:
        return None, None
    for sep in (":", "—", "–", "-"):
        if sep in text:
            head, _, tail = text.partition(sep)
            head, tail = head.strip(), tail.strip()
            if head and tail:
                return clean_text(head, 200), clean_text(tail, 1000)
    return None, None


# --------------------------------------------------------------------------- текстовый fallback

def _in_recommend_block(node) -> bool:
    parent = node
    depth = 0
    while parent is not None and depth < 7:
        if isinstance(parent, Tag):
            marker = " ".join(filter(None, [
                " ".join(parent.get("class", []) or []),
                parent.get("id") or "",
                parent.get("data-role") or "",
            ]))
            if marker.strip() and RECOMMEND_RE.search(marker):
                return True
        parent = parent.parent
        depth += 1
    return False


def price_from_text(soup: BeautifulSoup, product_url: str) -> float | None:
    """Ищет цену в видимом тексте, игнорируя блоки рекомендаций и ссылки
    на другие товары. Используется только там, где нет разметки."""
    for text_node in soup.find_all(string=PRICE_TEXT_RE):
        parent = text_node.parent
        if parent is None:
            continue
        if _in_recommend_block(parent):
            continue
        link = parent.find("a", href=True) or parent.find_parent("a", href=True)
        if link is not None and link.get("href", "").rstrip("/") != product_url.rstrip("/"):
            continue
        match = PRICE_TEXT_RE.search(str(text_node))
        if not match:
            continue
        value = parse_price(match.group(1))
        if value is not None:
            return value
    return None


def article_from_text(soup: BeautifulSoup) -> str | None:
    """Ищет артикул в видимом тексте («Артикул PL71502-12», «арт. 9810725200»).

    Значение обязано содержать цифру — иначе цепляется мусор из подсказок
    поиска («Введите артикул или название коллекции»).
    """
    text = soup.get_text(" ", strip=True)
    for match in ARTICLE_TEXT_RE.finditer(text):
        value = clean_text(match.group(1), 100)
        if value and any(ch.isdigit() for ch in value):
            return value
    return None


def from_text(soup: BeautifulSoup) -> Extraction:
    """Fallback: h1 + цена в тексте + артикул + наличие + характеристики."""
    out = Extraction(source="text")
    h1 = soup.find("h1")
    out.title = clean_text(h1.get_text(" ", strip=True), 500) if h1 else None
    for name in ("description",):
        meta = soup.find("meta", attrs={"name": name}) or soup.find(
            "meta", attrs={"property": "og:description"})
        if meta is not None:
            out.description = clean_text(meta.get("content"), 4000)
            break
    og_image = soup.find("meta", attrs={"property": "og:image"})
    if og_image is not None:
        out.image_url = clean_text(og_image.get("content"), 1000)
    out.price = price_from_text(soup, "")
    # артикул
    body_text = soup.get_text(" ", strip=True)
    for article_match in ARTICLE_TEXT_RE.finditer(body_text):
        value = clean_text(article_match.group(1), 100)
        if value and any(ch.isdigit() for ch in value):
            out.seller_article = value
            break
    if out.seller_article is None:
        out.seller_article = article_from_text(soup)
    # наличие
    if OUT_STOCK_RE.search(body_text):
        out.availability = "OutOfStock"
    elif IN_STOCK_RE.search(body_text):
        out.availability = "InStock"
    # характеристики
    for dl in soup.find_all("dl"):
        for dt in dl.find_all("dt"):
            dd = dt.find_next_sibling("dd")
            if dd is None:
                continue
            name = clean_text(dt.get_text(" ", strip=True), 200)
            value = clean_text(dd.get_text(" ", strip=True), 1000)
            if name and value:
                out.attributes.setdefault(name, value)
    for table in soup.find_all("table"):
        for tr in table.find_all("tr"):
            cells = tr.find_all(["th", "td"])
            if len(cells) >= 2:
                name = clean_text(cells[0].get_text(" ", strip=True), 200)
                value = clean_text(cells[1].get_text(" ", strip=True), 1000)
                if name and value:
                    out.attributes.setdefault(name, value)
    return out


# --------------------------------------------------------------------------- сборка

def _breadcrumbs(soup: BeautifulSoup) -> list[str]:
    """Хлебные крошки. Отсекаем мега-меню: не больше 12 пунктов."""
    out: list[str] = []
    seen: set[str] = set()
    for sel in (
        '.breadcrumbs a',
        'nav[aria-label*="readcrumb"] a',
        '.breadcrumb a',
        '[class*="breadcrumb"] a',
    ):
        for node in soup.select(sel):
            text = clean_text(node.get_text(" ", strip=True), 120)
            href = node.get("href") or ""
            if not text or "?" in href:
                continue
            if text.lower() in seen or text.lower() in {"главная", "home", "каталог"}:
                continue
            seen.add(text.lower())
            out.append(text)
        if out:
            break
    if len(out) > 12:
        return []
    return out


def classify_page_type(url: str, is_product: bool, soup: BeautifulSoup | None = None) -> str:
    lowered = url.lower()
    if "/reviews" in lowered or "/otzyv" in lowered:
        return "review"
    if is_product:
        return "product"
    for marker in ("/blog/", "/news/", "/article", "/magazine/", "/seminar/", "/press", "/news-",
                   "/blog", "/articles/", "/post"):
        if marker in lowered:
            return "news"
    if soup is not None:
        if soup.select_one("h1") is None and soup.select('[class*="product-card"], [itemtype*="Product"]'):
            return "category"
        if len(soup.select('[class*="catalog"], [class*="category"] a')) > 20:
            return "category"
    return "other"


def extract(html: str, url: str, domain_cfg, min_price: float = 10.0) -> Extraction:
    """Главная точка входа: разбирает HTML карточки.

    `domain_cfg` — DomainConfig: используются паттерны URL, селекторы и
    разрешённый режим structured_data.
    """
    soup = BeautifulSoup(html, "html.parser")
    if any(pattern.search(url) for pattern in GLOBAL_EXCLUDE_PATTERNS):
        out = Extraction(page_type="review")
        out.notes = "excluded_global_review_pattern"
        return out
    if domain_cfg.exclude_patterns and domain_cfg.is_excluded(url):
        out = Extraction(page_type=classify_page_type(url, False, soup))
        out.notes = "excluded_by_url_pattern"
        return out

    result = Extraction()
    nodes = jsonld_nodes(soup)
    product_node = find_product_node(nodes)

    if product_node is not None:
        result.merge(from_jsonld(product_node), "jsonld")
    micro = from_microdata(soup)
    if micro.title or micro.price is not None or micro.availability:
        result.merge(micro, "microdata")
    css = from_css(soup, domain_cfg.selectors or {})
    if css.title or css.price is not None:
        result.merge(css, "css")
    if domain_cfg.structured_data == "text" and (result.title is None or result.price is None):
        result.merge(from_text(soup), "text")
    # артикул ищем в тексте всегда: без него карточка не проходит валидацию
    if not (result.seller_article or result.manufacturer_article or result.model):
        result.seller_article = article_from_text(soup)

    # хлебные крошки — источник категории
    crumbs = _breadcrumbs(soup)
    if crumbs and result.title:
        # последняя крошка часто повторяет название товара — она нам не нужна
        title_low = result.title.strip().lower()
        last_low = crumbs[-1].strip().lower()
        code = title_low.split()[-1] if title_low else ""
        if last_low == title_low or (len(code) >= 4 and code in last_low):
            crumbs = crumbs[:-1]
    if crumbs:
        result.category_path = result.category_path or " / ".join(crumbs)
        result.category = result.category or crumbs[-1]
        result.subcategory = result.subcategory or (crumbs[-2] if len(crumbs) > 1 else None)

    # canonical
    if not result.canonical_url:
        link = soup.find("link", attrs={"rel": re.compile("canonical", re.I)})
        if link is not None:
            result.canonical_url = link.get("href")

    # sanity-фильтр цены: price < 10 → цены нет
    if result.price is not None and result.price < min_price:
        result.price = None
        result.availability = "OutOfStock"
        result.notes = (result.notes + "; " if result.notes else "") + "price_below_sanity_filter"

    # валидация карточки: URL по паттерну И (JSON-LD Product ИЛИ маркеры)
    url_matches = domain_cfg.is_product_url(url)
    has_markers = bool(result.title) and (
        result.price is not None or result.availability is not None
    ) and bool(result.seller_article or result.manufacturer_article or result.model)
    if url_matches and product_node is not None:
        result.is_product = True
        result.source = "jsonld"
    elif url_matches and has_markers:
        result.is_product = True
        result.source = result.source or "microdata"
    elif product_node is not None:
        # JSON-LD Product есть, но URL не подошёл под паттерн: фиксируем
        # для последующего расширения паттерна, товаром не считаем.
        result.is_product = False
        result.notes = (result.notes + "; " if result.notes else "") + "jsonld_product_but_url_pattern_miss"
    elif has_markers:
        result.is_product = False
        result.notes = (result.notes + "; " if result.notes else "") + "markers_but_url_pattern_miss"

    if not result.is_product:
        result.page_type = classify_page_type(url, False, soup)
        result.price = None
        result.availability = None
    else:
        result.page_type = "product"
        if result.availability is None:
            result.availability = "OutOfStock" if result.price is None else "InStock"
        if result.currency is None:
            result.currency = "RUB"
    return result
