"""Рекурсивный разбор sitemap: sitemapindex / urlset, вложенные .gz."""
from __future__ import annotations

import gzip
import re
from dataclasses import dataclass

from .http_client import HttpClient

_LOC_RE = re.compile(r"<loc>\s*(.*?)\s*</loc>", re.S | re.I)
_INDEX_RE = re.compile(r"<sitemapindex", re.I)


@dataclass
class SitemapResult:
    kind: str            # 'index' | 'urlset'
    locs: list[str]


def parse_sitemap(data: bytes) -> SitemapResult:
    """Разбирает байты sitemap (gz распаковывается по сигнатуре)."""
    if data[:2] == b"\x1f\x8b":
        try:
            data = gzip.decompress(data)
        except OSError:
            pass
    text = data.decode("utf-8", "replace")
    locs = [m.strip() for m in _LOC_RE.findall(text)]
    kind = "index" if _INDEX_RE.search(text) else "urlset"
    return SitemapResult(kind=kind, locs=locs)


def collect_sitemap_urls(
    http: HttpClient,
    sitemap_urls: list[str],
    domain: str,
    max_depth: int = 4,
    max_items: int = 400_000,
) -> tuple[list[tuple[str, str]], list[str], list[str]]:
    """Обходит sitemap index рекурсивно.

    Возвращает: список пар (loc, sitemap-файл-источник), список использованных
    sitemap-файлов и список ошибок обхода.
    """
    visited: set[str] = set()
    pairs: list[tuple[str, str]] = []
    used: list[str] = []
    errors: list[str] = []
    queue = [(u, 0) for u in sitemap_urls]

    while queue:
        url, depth = queue.pop(0)
        if url in visited or depth > max_depth or len(pairs) >= max_items:
            continue
        visited.add(url)
        res = http.get(url, domain)
        if not res.ok or res.text is None:
            errors.append(f"{url} -> http={res.status} err={res.error}")
            continue
        parsed = parse_sitemap(res.text.encode("utf-8", "replace"))
        used.append(url)
        if parsed.kind == "index":
            for child in parsed.locs:
                queue.append((child, depth + 1))
        else:
            pairs.extend((loc, url) for loc in parsed.locs)
            if len(pairs) >= max_items:
                break
    return pairs, used, errors
