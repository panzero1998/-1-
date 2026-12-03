"""Этап 0 — проба домена: коды ответов, антибот, структура карточки.

Результат пробы — таблица селекторов домена (раздел 7 промта): мы сохраняем
сырой HTML карточек в data/samples и собираем кандидатов в CSS-селекторы.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

from .config import DomainConfig
from .http_client import HttpClient
from .sitemap import collect_sitemap_urls
from .util import utcnow

CURRENCY_RE = re.compile(r"(₽|руб(?:\.|ля|лей)?|\bр\.)", re.I)
ARTICLE_RE = re.compile(r"артикул|код\s+товара|sku|mpn", re.I)
STOCK_RE = re.compile(r"в\s+наличии|нет\s+в\s+наличии|под\s+заказ|наличие", re.I)
BRAND_RE = re.compile(r"бренд|производитель|коллекция", re.I)


def _class_of(node) -> str | None:
    if node is None:
        return None
    classes = node.get("class") or []
    if classes:
        return "." + ".".join(classes[:3])
    node_id = node.get("id")
    return f"#{node_id}" if node_id else None


def _short_text(node) -> str:
    return node.get_text(" ", strip=True)[:80]


def discover_selectors(html: str) -> dict:
    """Кандидаты в селекторы: цена/артикул/наличие/бренд по классам элементов."""
    soup = BeautifulSoup(html, "html.parser")
    hints: dict = {"price": [], "article": [], "availability": [], "brand": [], "h1": None}

    def collect(pattern: re.Pattern, max_len: int = 60) -> list[str]:
        counter: Counter = Counter()
        for node in soup.find_all(string=pattern):
            parent = node.parent
            if parent is None:
                continue
            text = parent.get_text(" ", strip=True)
            if not text or len(text) > max_len:
                continue
            selector = _class_of(parent)
            if selector:
                counter[selector] += 1
        return [sel for sel, _ in counter.most_common(4)]

    hints["price"] = collect(CURRENCY_RE)
    hints["article"] = collect(ARTICLE_RE, max_len=120)
    hints["availability"] = collect(STOCK_RE, max_len=120)
    hints["brand"] = collect(BRAND_RE, max_len=120)
    h1 = soup.find("h1")
    hints["h1"] = _class_of(h1)
    return hints


def detect_structured_data(html: str) -> dict:
    """Есть ли JSON-LD Product / microdata."""
    from .extract import find_product_node, jsonld_nodes

    soup = BeautifulSoup(html, "html.parser")
    nodes = jsonld_nodes(soup)
    product_node = find_product_node(nodes)
    micro = soup.select_one('[itemtype*="schema.org/Product"]')
    return {
        "jsonld_product": product_node is not None,
        "jsonld_types": sorted({str(n.get("@type")) for n in nodes if n.get("@type")})[:8],
        "microdata_product": micro is not None,
        "microdata_price": bool(soup.select_one('[itemprop="price"]')),
        "microdata_availability": bool(soup.select_one('[itemprop="availability"]')),
    }


def probe_domain(dc: DomainConfig, http: HttpClient, samples_dir: Path, sample_count: int = 3) -> dict:
    """Обходит домен по Этапу 0 и возвращает отчёт."""
    report: dict = {
        "domain": dc.domain,
        "base_url": dc.base_url,
        "probed_at": utcnow(),
        "channel": dc.channel,
        "homepage": None,
        "robots": None,
        "sitemaps": [],
        "sitemap_errors": [],
        "sample_urls": [],
        "samples": [],
    }

    home = http.get(dc.base_url + "/", dc.domain)
    report["homepage"] = {"status": home.status, "elapsed": round(home.elapsed, 2),
                          "error": home.error}

    robots = http.get(dc.base_url + "/robots.txt", dc.domain)
    report["robots"] = {"status": robots.status,
                         "has_sitemap": bool(robots.text and "Sitemap:" in robots.text)}

    pairs, used, errors = collect_sitemap_urls(http, dc.sitemap, dc.domain)
    report["sitemaps"] = used[:20]
    report["sitemap_errors"] = errors[:10]
    product_pairs = [(u, s) for u, s in pairs if dc.is_product_url(u)]
    report["sitemap_total_urls"] = len(pairs)
    report["sitemap_product_urls"] = len(product_pairs)

    # если в sitemap нет товарных URL — берём примеры из конфига
    candidates = [u for u, _ in product_pairs] or list(dc.sitemap_examples or [])
    sample_urls = candidates[:sample_count]
    report["sample_urls"] = sample_urls

    domain_dir = samples_dir / dc.domain
    domain_dir.mkdir(parents=True, exist_ok=True)
    for index, url in enumerate(sample_urls, start=1):
        res = http.get(url, dc.domain)
        entry = {"url": url, "status": res.status, "elapsed": round(res.elapsed, 2),
                 "error": res.error}
        if res.ok and res.text:
            path = domain_dir / f"sample_{index}.html"
            path.write_text(res.text, encoding="utf-8")
            entry["saved"] = str(path)
            entry["structured_data"] = detect_structured_data(res.text)
            entry["selector_hints"] = discover_selectors(res.text)
            entry["title"] = (BeautifulSoup(res.text, "html.parser").find("h1")
                              .get_text(" ", strip=True)[:200]
                              if BeautifulSoup(res.text, "html.parser").find("h1") else None)
        report["samples"].append(entry)
    return report


def write_report(reports: list[dict], path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
