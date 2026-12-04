"""Status labels for domains with real crawl activity and access blockers."""
from __future__ import annotations

import re

_STATUS_NOTE_RE = re.compile(r"СТАТУС\s*:\s*([^.;\n]+)", re.IGNORECASE)


def unavailable_status(notes: str = "", channel: str = "") -> str | None:
    """Return an explicit configured wait state, never a false completion label."""
    match = _STATUS_NOTE_RE.search(notes or "")
    if not match:
        return None

    marker = match.group(1).strip()
    note_lower = (notes or "").lower()
    channel_lower = (channel or "").lower()
    needs_ru_ip = (
        channel_lower == "proxy"
        or "ru-ip" in note_lower
        or "ru residential" in note_lower
        or "residential proxy" in note_lower
    )
    needs_firecrawl = channel_lower == "firecrawl" or "firecrawl" in note_lower

    if needs_ru_ip and needs_firecrawl:
        return "ЖДЁТ Firecrawl или RU-IP/residential proxy"
    if needs_ru_ip:
        return "ЖДЁТ RU-IP/residential proxy"
    if needs_firecrawl:
        return "ЖДЁТ Firecrawl/разрешённый браузерный канал"
    return marker


def progress_next_action(next_action: str = "", notes: str = "", channel: str = "") -> str:
    """Never expose a blocked domain as done or ready for extraction."""
    if unavailable_status(notes, channel):
        return "waiting_access"
    return next_action or ""


def waiting_access_action(notes: str = "", channel: str = "") -> str:
    """Describe the permitted next channel without suggesting CAPTCHA bypass."""
    if not _STATUS_NOTE_RE.search(notes or ""):
        return ""

    note_lower = (notes or "").lower()
    channel_lower = (channel or "").lower()
    actions: list[str] = []
    if channel_lower == "firecrawl" or "firecrawl" in note_lower:
        actions.append("разрешённый Firecrawl/браузерный канал")
    if (
        channel_lower == "proxy"
        or "ru-ip" in note_lower
        or "ru residential" in note_lower
        or "residential proxy" in note_lower
    ):
        actions.append("RU-IP/residential proxy")
    if not actions:
        actions.append("разрешённый канал доступа")

    action = "дождаться " + " или ".join(actions)
    if "captcha" in note_lower:
        action += "; CAPTCHA не обходить"
    return action


def domain_status(
    discovered: int,
    verified: int,
    extracted: int,
    duplicates: int,
    errors: int,
    queue_remaining: int,
    notes: str = "",
    channel: str = "",
) -> str:
    """Classify a domain without treating any blocked domain as complete."""
    blocked = unavailable_status(notes, channel)
    if blocked:
        return blocked

    has_activity = any((discovered, verified, extracted, duplicates))
    if not has_activity:
        if queue_remaining > 0:
            return "В РАБОТЕ (нет подтверждённых результатов)"
        return "НЕТ ДАННЫХ (не разведан)"

    if queue_remaining > 0:
        return "В РАБОТЕ (с ошибками)" if errors else "В РАБОТЕ"
    if errors:
        return "ЗАВЕРШЁН (с ошибками)"
    return "ЗАВЕРШЁН"
