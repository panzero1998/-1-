"""Выгрузка в Google Drive.

Ограничения из раздела 8 (п. 7) промта:
  * загрузки строго последовательные, 1 файл за вызов;
  * пауза >= 16 секунд между файлами (иначе Drive rate-limits и падает с
    `file_transfer_failed: Merge is rate-limiting file uploads`);
  * файл больше 100 МБ в Drive не уходит — режем на части заранее.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

MIN_UPLOAD_PAUSE_SECONDS = 16
MAX_FILE_BYTES = 25 * 1024 * 1024

MIME_TYPES = {
    ".txt": "text/plain",
    ".csv": "text/csv",
    ".jsonl": "application/x-ndjson",
    ".gz": "application/gzip",
    ".json": "application/json",
}


def split_large_file(path: Path, chunk_size: int = MAX_FILE_BYTES) -> list[Path]:
    """Режет файл на части по 25 МБ (лимит репозитория-приёмника)."""
    if path.stat().st_size <= chunk_size:
        return [path]
    parts: list[Path] = []
    with open(path, "rb") as src:
        index = 0
        while True:
            chunk = src.read(chunk_size)
            if not chunk:
                break
            part = path.with_suffix(path.suffix + f".part{index:03d}")
            part.write_bytes(chunk)
            parts.append(part)
            index += 1
    return parts


def build_upload_plan(exports_dir: Path, version: int) -> list[dict]:
    """План выгрузки: имя с версией, mime, размер, пауза после загрузки."""
    exports_dir = Path(exports_dir)
    plan: list[dict] = []
    for path in sorted(exports_dir.iterdir()):
        if not path.is_file():
            continue
        if path.suffix == ".tmp":
            continue
        for part in split_large_file(path):
            name = f"{part.stem}_v{version}{part.suffix}"
            if part != path:
                name = f"{part.stem.replace(part.suffix, '')}_v{version}{part.suffix}"
            plan.append({
                "name": name,
                "path": str(part),
                "mime": MIME_TYPES.get(part.suffix, "application/octet-stream"),
                "size": part.stat().st_size,
                "pause_after_seconds": MIN_UPLOAD_PAUSE_SECONDS,
            })
    return plan


def save_plan(plan: list[dict], path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def upload_with_pause(upload_callable, plan: list[dict], log=print) -> list[dict]:
    """Последовательная выгрузка с паузой >= 16 секунд между файлами."""
    done: list[dict] = []
    for index, item in enumerate(plan):
        log(f"[drive] ({index + 1}/{len(plan)}) {item['name']} ({item['size']} байт)")
        upload_callable(item)
        done.append(item)
        if index < len(plan) - 1:
            time.sleep(MIN_UPLOAD_PAUSE_SECONDS)
    return done
