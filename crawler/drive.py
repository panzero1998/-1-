"""Выгрузка в Google Drive.

Ограничения из раздела 8 (п. 7) промта:
  * загрузки строго последовательные, 1 файл за вызов;
  * пауза >= 16 секунд между файлами (иначе Drive rate-limits и падает с
    `file_transfer_failed: Merge is rate-limiting file uploads`);
  * файл больше 100 МБ в Drive не уходит — режем на части заранее.
"""
from __future__ import annotations

import gzip
import json
import shutil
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


def _versioned_name(path: Path, version: int) -> str:
    """Имя файла с версией: categories.csv.gz -> categories_v1.csv.gz."""
    name = path.name
    tail = ""
    if name.endswith(".gz"):
        name, tail = name[:-3], ".gz"
    if name.lower().endswith(".csv"):
        base, ext = name[:-4], ".csv"
    else:
        base, ext = Path(name).stem, Path(name).suffix
    return f"{base}_v{version}{ext}{tail}"


# Канонический порядок выгрузки в Drive. Первые три файла уже загружены,
# поэтому порядок менять нельзя: он же зафиксирован в NIGHT_STATUS.
# compress=True означает, что перед выгрузкой файл пакуется в .gz.
PUBLISH_MANIFEST: tuple[tuple[str, str, str, bool], ...] = (
    ("NIGHT_STATUS.txt", "NIGHT_STATUS_v{version}.txt", "text/plain", False),
    ("products_full.csv", "products_full_v{version}.csv", "text/csv", False),
    ("product_attributes.jsonl", "product_attributes_v{version}.jsonl", "application/x-ndjson", False),
    ("crawl_progress.csv", "crawl_progress_v{version}.csv", "text/csv", False),
    ("crawl_errors.csv", "crawl_errors_v{version}.csv.gz", "application/gzip", True),
    ("verified_product_urls.csv", "verified_product_urls_v{version}.csv.gz", "application/gzip", True),
    ("categories.csv.gz", "categories_v{version}.csv.gz", "application/gzip", False),
)


def gzip_copy(source: Path, target: Path) -> Path:
    """Сжимает файл в .gz рядом с ним (идемпотентно)."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(source, "rb") as src:
        with gzip.open(target, "wb", compresslevel=9) as dst:
            shutil.copyfileobj(src, dst)
    return target


def build_upload_plan(exports_dir: Path, version: int) -> list[dict]:
    """План выгрузки по манифесту: имя с версией, mime, размер, пауза."""
    exports_dir = Path(exports_dir)
    plan: list[dict] = []
    for source_name, drive_name, mime, compress in PUBLISH_MANIFEST:
        source = exports_dir / source_name
        if not source.is_file():
            continue
        if compress:
            path = source.with_suffix(source.suffix + ".gz")
            if not path.is_file() or path.stat().st_mtime < source.stat().st_mtime:
                gzip_copy(source, path)
        else:
            path = source
        for part in split_large_file(path):
            plan.append({
                "name": drive_name.format(version=version) if part is path
                        else _versioned_name(part, version),
                "path": str(part),
                "mime": mime,
                "size": part.stat().st_size,
                "pause_after_seconds": MIN_UPLOAD_PAUSE_SECONDS,
            })
    return plan


def save_plan(plan: list[dict], path: Path) -> Path:
    """Сохраняет внутренний план вместе с локальными путями для оператора."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def save_public_plan(plan: list[dict], path: Path, version: int) -> Path:
    """Создаёт публикуемый план без локальных workspace-путей.

    Сам JSON-план не включается в собственный список: его отправляют восьмым,
    после последнего файла манифеста, с той же обязательной паузой.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    public_items = [
        {key: item[key] for key in ("name", "mime", "size", "pause_after_seconds")}
        for item in plan
    ]
    final_name = public_items[-1]["name"] if public_items else None
    document = {
        "version": version,
        "minimum_pause_seconds_between_files": MIN_UPLOAD_PAUSE_SECONDS,
        "upload_order": public_items,
        "upload_plan_file": {
            "name": path.name,
            "mime": "application/json",
            "upload_after": final_name,
            "pause_after_seconds": MIN_UPLOAD_PAUSE_SECONDS,
            "position": "last; not repeated in upload_order",
        },
    }
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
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
