"""Загрузка конфигурации доменов и лимитов прогона."""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"


@dataclass
class DomainConfig:
    """Описание одного сайта-конкурента."""

    domain: str
    base_url: str
    sitemap: list[str] = field(default_factory=list)
    sitemap_examples: list[str] = field(default_factory=list)
    product_patterns: list[str] = field(default_factory=list)
    exclude_patterns: list[str] = field(default_factory=list)
    category_seeds: list[str] = field(default_factory=list)
    pagination: dict = field(default_factory=dict)
    channel: str = "direct"            # direct | proxy | firecrawl | pending
    structured_data: str = "jsonld"    # jsonld | microdata | css | text
    selectors: dict = field(default_factory=dict)
    workers: int = 4
    delay: float = 0.15
    notes: str = ""
    status: str = "new"

    # --- скомпилированные паттерны (лениво, один раз на домен) ---
    _product_re: list[re.Pattern] = field(default_factory=list, repr=False)
    _exclude_re: list[re.Pattern] = field(default_factory=list, repr=False)

    def compile_patterns(self) -> None:
        self._product_re = [re.compile(p) for p in self.product_patterns]
        self._exclude_re = [re.compile(p) for p in self.exclude_patterns]

    def is_product_url(self, url: str) -> bool:
        """Товарный URL? Паттерн совпал И нет исключающего паттерна."""
        for pat in self._exclude_re:
            if pat.search(url):
                return False
        return any(pat.search(url) for pat in self._product_re)

    def is_excluded(self, url: str) -> bool:
        return any(pat.search(url) for pat in self._exclude_re)


@dataclass
class Settings:
    user_agent: str = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
    timeout: int = 30
    max_attempts: int = 3
    warmup_limit: int = 60
    soft_deadline_seconds: int = 780
    default_workers: int = 4
    default_delay: float = 0.15
    batch_limit: int = 1500
    min_price: float = 10.0
    proxy_url: str | None = None
    drive_folder_id: str | None = None

    @classmethod
    def load(cls, path: Path | None = None) -> "Settings":
        path = path or (CONFIG_DIR / "settings.json")
        data: dict = {}
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
        env = os.environ
        if env.get("HTTP_PROXY_URL"):
            data["proxy_url"] = env["HTTP_PROXY_URL"]
        if env.get("GOOGLE_DRIVE_FOLDER_ID"):
            data["drive_folder_id"] = env["GOOGLE_DRIVE_FOLDER_ID"]
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in known})


def load_domains(path: Path | None = None) -> list[DomainConfig]:
    """Читает config/domains.json и возвращает список доменов."""
    path = path or (CONFIG_DIR / "domains.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    out: list[DomainConfig] = []
    for item in data.get("domains", []):
        known = {f for f in DomainConfig.__dataclass_fields__ if not f.startswith("_")}
        kwargs = {k: v for k, v in item.items() if k in known}
        dc = DomainConfig(**kwargs)
        dc.compile_patterns()
        out.append(dc)
    return out


def get_domain(domains: list[DomainConfig], name: str) -> DomainConfig | None:
    for dc in domains:
        if dc.domain == name:
            return dc
    return None
