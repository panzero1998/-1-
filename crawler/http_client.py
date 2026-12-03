"""HTTP-клиент с учётом лимитов промта: ретраи только на транзиентных ошибках,
per-domain пауза между запросами, опциональная прокси-поддержка."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass

import requests

from .config import Settings
from .util import normalize_url

TRANSIENT_STATUS = {429, 500, 502, 503, 504, 507, 522, 524}
PERMANENT_STATUS = {404, 410, 401, 403}


@dataclass
class FetchResult:
    url: str
    status: int | None
    final_url: str | None
    text: str | None
    error: str | None
    elapsed: float = 0.0

    @property
    def ok(self) -> bool:
        return self.status is not None and 200 <= self.status < 300

    @property
    def permanent(self) -> bool:
        return self.status in PERMANENT_STATUS


class RateLimiter:
    """Минимальная пауза между запросами к одному домену."""

    def __init__(self, delay: float) -> None:
        self.delay = max(0.0, delay)
        self._last: dict[str, float] = {}
        self._lock = threading.Lock()

    def wait(self, domain: str) -> None:
        if self.delay <= 0:
            return
        with self._lock:
            now = time.monotonic()
            prev = self._last.get(domain, 0.0)
            pause = self.delay - (now - prev)
            if pause > 0:
                time.sleep(pause)
            self._last[domain] = time.monotonic()


class HttpClient:
    """Обёртка над requests.Session: ретраи, паузы, прокси."""

    def __init__(self, settings: Settings, domain_delays: dict[str, float] | None = None) -> None:
        self.settings = settings
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": settings.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
        })
        if settings.proxy_url:
            self.session.proxies = {"http": settings.proxy_url, "https": settings.proxy_url}
        self._limiters: dict[str, RateLimiter] = {}
        self._lock = threading.Lock()
        self._domain_delays = domain_delays or {}

    def limiter(self, domain: str) -> RateLimiter:
        with self._lock:
            if domain not in self._limiters:
                delay = self._domain_delays.get(domain, self.settings.default_delay)
                self._limiters[domain] = RateLimiter(delay)
            return self._limiters[domain]

    def get(self, url: str, domain: str, attempts: int | None = None) -> FetchResult:
        """GET с ретраями. Перманентные коды (404/410/403) не ретраятся."""
        attempts = attempts or self.settings.max_attempts
        limiter = self.limiter(domain)
        last: FetchResult = FetchResult(url=url, status=None, final_url=None, text=None,
                                        error="not attempted")
        for attempt in range(1, attempts + 1):
            limiter.wait(domain)
            started = time.monotonic()
            try:
                resp = self.session.get(url, timeout=self.settings.timeout, allow_redirects=True)
                elapsed = time.monotonic() - started
                last = FetchResult(
                    url=url,
                    status=resp.status_code,
                    final_url=normalize_url(resp.url),
                    text=resp.text if resp.encoding else resp.content.decode("utf-8", "replace"),
                    error=None,
                    elapsed=elapsed,
                )
                if resp.status_code in TRANSIENT_STATUS and attempt < attempts:
                    time.sleep(min(2 ** attempt, 8))
                    continue
                return last
            except requests.RequestException as exc:
                last = FetchResult(url=url, status=None, final_url=None, text=None,
                                   error=f"{type(exc).__name__}: {exc}",
                                   elapsed=time.monotonic() - started)
                if attempt < attempts:
                    time.sleep(min(2 ** attempt, 8))
                    continue
                return last
        return last
