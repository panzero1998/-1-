"""SQLite-хранилище: схема, PRAGMA, автовосстановление из .gz, бэкап."""
from __future__ import annotations

import gzip
import os
import shutil
import sqlite3
from pathlib import Path

# Схема ровно по разделу 3 промта (IF NOT EXISTS — идемпотентная инициализация).
SCHEMA = """
CREATE TABLE IF NOT EXISTS domains(
    id INTEGER PRIMARY KEY, domain TEXT UNIQUE NOT NULL, base_url TEXT,
    robots_txt TEXT, sitemap_index TEXT, status TEXT, last_crawl TEXT, notes TEXT
);

CREATE TABLE IF NOT EXISTS url_frontier(
    id INTEGER PRIMARY KEY, domain TEXT NOT NULL, url TEXT NOT NULL,
    url_hash TEXT UNIQUE NOT NULL, status TEXT DEFAULT 'discovered',
    priority INTEGER DEFAULT 5, attempts INTEGER DEFAULT 0,
    last_checked TEXT, http_status INTEGER, final_url TEXT, page_type TEXT,
    source TEXT, created_at TEXT, updated_at TEXT
);

CREATE TABLE IF NOT EXISTS url_discovery(
    id INTEGER PRIMARY KEY, domain TEXT NOT NULL, url TEXT NOT NULL,
    source TEXT, sitemap_url TEXT, discovered_at TEXT,
    UNIQUE(domain, url, source)
);

CREATE TABLE IF NOT EXISTS url_checks(
    id INTEGER PRIMARY KEY, domain TEXT NOT NULL, url TEXT NOT NULL,
    checked_at TEXT, http_status INTEGER, final_url TEXT, page_type TEXT,
    is_product INTEGER, is_category INTEGER, is_error INTEGER, notes TEXT
);

CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY, domain TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
    canonical_url TEXT, title TEXT, brand TEXT, manufacturer_article TEXT,
    seller_article TEXT, model TEXT, barcode TEXT, category TEXT,
    subcategory TEXT, category_path TEXT, price REAL, currency TEXT,
    availability TEXT, region TEXT, http_status INTEGER, final_url TEXT,
    page_type TEXT, source TEXT, checked_at TEXT, attributes_json TEXT,
    description TEXT, image_url TEXT
);

CREATE TABLE IF NOT EXISTS product_attributes(
    id INTEGER PRIMARY KEY, product_id INTEGER, domain TEXT, url TEXT,
    attr_name TEXT, attr_value TEXT, attr_group TEXT,
    FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY, domain TEXT NOT NULL, url TEXT NOT NULL,
    name TEXT, parent_url TEXT, level INTEGER, path TEXT, source TEXT,
    UNIQUE(domain, url)
);

CREATE TABLE IF NOT EXISTS crawl_errors(
    id INTEGER PRIMARY KEY, domain TEXT, url TEXT, stage TEXT,
    error_type TEXT, message TEXT, http_status INTEGER, occurred_at TEXT
);

CREATE TABLE IF NOT EXISTS crawl_progress(
    id INTEGER PRIMARY KEY, domain TEXT UNIQUE, discovered INTEGER,
    verified INTEGER, extracted INTEGER, duplicates INTEGER,
    errors INTEGER, queue_remaining INTEGER, last_update TEXT, next_action TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_frontier_hash ON url_frontier(url_hash);
CREATE INDEX IF NOT EXISTS idx_frontier_domain_status ON url_frontier(domain, status);
CREATE INDEX IF NOT EXISTS idx_frontier_priority ON url_frontier(domain, priority, id);
CREATE INDEX IF NOT EXISTS idx_discovery_domain ON url_discovery(domain);
CREATE INDEX IF NOT EXISTS idx_checks_domain ON url_checks(domain);
CREATE INDEX IF NOT EXISTS idx_products_domain ON products(domain);
CREATE INDEX IF NOT EXISTS idx_products_price ON products(domain, price);
CREATE UNIQUE INDEX IF NOT EXISTS idx_attrs_unique
    ON product_attributes(product_id, attr_name, attr_value);
CREATE INDEX IF NOT EXISTS idx_categories_domain ON categories(domain);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    """Открывает БД с обязательными PRAGMA (WAL + busy_timeout + synchronous)."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=60, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=60000")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def _restore_from_backup(db_path: Path, backup_path: Path) -> bool:
    """Атомарно распаковывает .gz рядом с БД: .restoring -> rename."""
    if not backup_path.exists():
        return False
    tmp = db_path.with_suffix(db_path.suffix + ".restoring")
    try:
        with gzip.open(backup_path, "rb") as src, open(tmp, "wb") as dst:
            shutil.copyfileobj(src, dst)
        if tmp.stat().st_size < 1024:
            tmp.unlink(missing_ok=True)
            return False
        os.replace(tmp, db_path)
        return True
    except OSError:
        tmp.unlink(missing_ok=True)
        return False


def init_db(db_path: str | Path, backup_path: str | Path | None = None) -> sqlite3.Connection:
    """Создаёт схему; при отсутствии/пустой БД восстанавливает её из .gz-бэкапа."""
    db_path = Path(db_path)
    backup_path = Path(backup_path) if backup_path else db_path.with_suffix(db_path.suffix + ".gz")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if not db_path.exists() or db_path.stat().st_size < 1_048_576:
        _restore_from_backup(db_path, backup_path)
    conn = connect(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def checkpoint(conn: sqlite3.Connection) -> None:
    """Сливает WAL в основной файл перед бэкапом."""
    try:
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except sqlite3.Error:
        pass
    conn.commit()


def backup_db(conn: sqlite3.Connection, db_path: str | Path, backup_path: str | Path) -> Path:
    """Checkpoint + gzip-сжатие БД в .gz (проверка целостности через gzip -t)."""
    db_path = Path(db_path)
    backup_path = Path(backup_path)
    checkpoint(conn)
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = backup_path.with_suffix(backup_path.suffix + ".tmp")
    with open(db_path, "rb") as src, gzip.open(tmp, "wb", compresslevel=6) as dst:
        shutil.copyfileobj(src, dst, length=1 << 20)
    os.replace(tmp, backup_path)
    # проверка целостности архива
    with gzip.open(backup_path, "rb") as fh:
        while fh.read(1 << 20):
            pass
    return backup_path
