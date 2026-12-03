"""Утилиты краулера: нормализация URL, хэш, парсинг цены, время.

Все функции чистые и детерминированные — на них построены юнит-тесты.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Параметры, которые не влияют на содержимое карточки и должны отсекаться
# при нормализации (иначе один товар превращается в десятки дублей).
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "utm_name", "utm_placeholder", "yclid", "gclid", "fbclid",
    "_ga", "_gl", "msclkid", "piwik_campaign", "piwik_kwd", "s_ref",
    "spm", "from", "referrer", "ref", "show", "promo_code", "discount",
}


def utcnow() -> str:
    """Текущее время UTC в ISO-формате, принятом во всех таблицах БД."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_url(url: str) -> str:
    """Канонический вид URL для дедупликации.

    Убирает: фрагмент `#...`, utm/трекинговые параметры, хвостовой слэш
    (кроме корня), приводит схему и хост к нижнему регистру. Порядок
    оставшихся параметров сохраняется — часть сайтов зависит от него.
    """
    if not url:
        return url
    parts = urlsplit(url.strip())
    scheme = (parts.scheme or "https").lower()
    netloc = parts.netloc.lower()
    # хост без credentials
    if "@" in netloc:
        netloc = netloc.split("@", 1)[1]
    path = parts.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/") or "/"
    keep = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k.lower() not in TRACKING_PARAMS]
    query = urlencode(keep)
    return urlunsplit((scheme, netloc, path, query, ""))


def url_hash(url: str) -> str:
    """SHA1 от нормализованного URL — уникальный ключ очереди."""
    return hashlib.sha1(normalize_url(url).encode("utf-8")).hexdigest()


def path_depth(url: str) -> int:
    """Количество значимых сегментов пути (для классификации разделов/товаров)."""
    path = urlsplit(url).path.strip("/")
    return len([p for p in path.split("/") if p]) if path else 0


_NUM_RE = re.compile(r"\d")


def parse_price(raw: object) -> float | None:
    """Приводит строку цены к float. Возвращает None, если цены нет.

    Поддерживает: `1 234 ₽`, `1 234,50 руб.`, `1234.50`, `12,50`, `1 234`.
    """
    if raw is None:
        return None
    if isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    text = str(raw)
    text = text.replace("\u00a0", " ").replace("\u2009", "").replace("\u202f", "")
    match = re.search(r"-?\d[\d ]*(?:[.,]\d+)*", text)
    if not match:
        return None
    s = match.group(0).replace(" ", "")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")      # 1.234,56
        else:
            s = s.replace(",", "")                       # 1,234.56
    elif "," in s:
        head, _, tail = s.rpartition(",")
        if len(tail) in (1, 2):
            s = f"{head}.{tail}"                         # 1234,56
        else:
            s = s.replace(",", "")                       # 1,234
    try:
        return float(s)
    except ValueError:
        return None


def parse_availability(raw: object) -> str | None:
    """Нормализует наличие к `InStock` / `OutOfStock` (schema.org)."""
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    tail = re.split(r"[/#]", text)[-1].strip().lower()
    if tail in ("instock", "in_stock", "in stock", "onlinesale", "limitedavailability"):
        return "InStock"
    return "OutOfStock"


def clean_text(value: object, limit: int = 4000) -> str | None:
    """Схлопывает пробелы, обрезает длину. None для пустых значений."""
    if value is None:
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    if not text:
        return None
    return text[:limit]


def truncate(value: str | None, limit: int = 2000) -> str | None:
    if value is None:
        return None
    return value[:limit]
