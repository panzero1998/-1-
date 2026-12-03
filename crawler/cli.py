"""CLI краулера: init / probe / discover / extract / export / status / backup."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

from .config import Settings, get_domain, load_domains
from .db import backup_db, init_db
from .drive import build_upload_plan, save_plan
from .export import export_all
from .http_client import HttpClient
from .pipeline import refresh_progress, stage_a, stage_b, stage_c
from .probe import probe_domain, write_report
from .util import utcnow

DEFAULT_DB = "data/crawler_master.sqlite3"


def _settings(args) -> Settings:
    settings = Settings.load()
    if getattr(args, "workers", None):
        settings.default_workers = args.workers
    if getattr(args, "delay", None) is not None:
        settings.default_delay = args.delay
    if getattr(args, "max_seconds", None):
        settings.soft_deadline_seconds = args.max_seconds
    return settings


def _client(args, settings: Settings, domains) -> HttpClient:
    delays = {dc.domain: dc.delay for dc in domains if dc.delay}
    http = HttpClient(settings, domain_delays=delays)
    http.min_price = settings.min_price
    return http


def _open(args) -> tuple[sqlite3.Connection, Settings]:
    settings = _settings(args)
    conn = init_db(args.db, args.backup)
    return conn, settings


def cmd_init(args) -> int:
    conn, _ = _open(args)
    conn.close()
    print(f"БД готова: {args.db}")
    return 0


def cmd_probe(args) -> int:
    conn, settings = _open(args)
    domains = load_domains()
    selected = _select(domains, args.domains)
    http = _client(args, settings, selected)
    out = Path(args.out)
    reports = []
    for dc in selected:
        print(f"[probe] {dc.domain} …")
        reports.append(probe_domain(dc, http, out, sample_count=args.samples))
        conn.execute("UPDATE domains SET status=?, last_crawl=? WHERE domain=?",
                     (reports[-1]["homepage"]["status"], utcnow(), dc.domain))
        conn.commit()
    path = write_report(reports, out / "probe_report.json")
    print(f"[probe] отчёт: {path}")
    conn.close()
    return 0


def cmd_discover(args) -> int:
    conn, settings = _open(args)
    domains = load_domains()
    selected = _select(domains, args.domains)
    http = _client(args, settings, selected)
    for dc in selected:
        print(f"[stage A] {dc.domain} …")
        stats_a = stage_a(conn, dc, http)
        print(f"  sitemap url: {stats_a.get('sitemap_urls', 0)}, "
              f"в очереди +{stats_a.get('added', 0)}")
        if not args.skip_stage_b:
            print(f"[stage B] {dc.domain} …")
            stats_b = stage_b(conn, dc, http,
                                 max_seconds=min(settings.soft_deadline_seconds, 90))
            print(f"  страниц разделов: {stats_b.get('category_pages', 0)}, "
                  f"в очереди +{stats_b.get('added', 0)}")
    conn.close()
    return 0


def cmd_extract(args) -> int:
    conn, settings = _open(args)
    domains = load_domains()
    selected = _select(domains, args.domains)
    http = _client(args, settings, selected)
    # Разминка: короткий батч 50-60 карточек СУММАРНО по всем доменам
    # (раздел 2 промта), а не по 60 на домен. Бюджет делится поровну.
    per_domain = 0
    if args.warmup:
        warmup_budget = settings.warmup_limit
        per_domain = max(1, warmup_budget // max(1, len(selected)))
        print(f"[warmup] бюджет {warmup_budget} карточек, на домен <= {per_domain}")
    for dc in selected:
        limit = args.limit or settings.batch_limit
        if args.warmup:
            limit = min(limit, per_domain)
        print(f"[stage C] {dc.domain} (лимит {limit}, дедлайн {settings.soft_deadline_seconds} c) …")
        stats = stage_c(conn, dc, http, limit=limit,
                        max_seconds=settings.soft_deadline_seconds,
                        workers=dc.workers or settings.default_workers)
        print(f"  извлечено: {stats.get('extracted', 0)}, "
              f"не-товар: {stats.get('nonproduct', 0)}, "
              f"дублей: {stats.get('duplicates', 0)}, "
              f"ошибок: {stats.get('errors', 0)}, "
              f"в очереди: {stats.get('queue_remaining', 0)}")
    conn.close()
    return 0


def cmd_export(args) -> int:
    conn, _ = _open(args)
    summary = export_all(conn, Path(args.exports), args.version, next_step=args.next_step or "")
    for name, count in summary.items():
        print(f"  {name}: {count}")
    plan = build_upload_plan(Path(args.exports), args.version)
    save_plan(plan, Path(args.exports) / "drive_upload_plan.json")
    print(f"План выгрузки в Drive: {len(plan)} файл(ов)")
    conn.close()
    return 0


def cmd_status(args) -> int:
    conn, _ = _open(args)
    rows = conn.execute(
        """SELECT p.domain, p.discovered, p.verified, p.extracted, p.duplicates, p.errors,
                  p.queue_remaining, p.next_action
           FROM crawl_progress p ORDER BY p.domain""").fetchall()
    print(f"{'домен':<24}{'найдено':>9}{'провер':>9}{'извлечено':>11}"
          f"{'дубли':>8}{'ошибки':>8}{'очередь':>9}  статус")
    for row in rows:
        print(f"{row['domain']:<24}{row['discovered'] or 0:>9}{row['verified'] or 0:>9}"
              f"{row['extracted'] or 0:>11}{row['duplicates'] or 0:>8}{row['errors'] or 0:>8}"
              f"{row['queue_remaining'] or 0:>9}  {row['next_action'] or ''}")
    total = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    attrs = conn.execute("SELECT COUNT(*) FROM product_attributes").fetchone()[0]
    print(f"\nИТОГО: товаров {total}, характеристик {attrs}")
    conn.close()
    return 0


def cmd_sample(args) -> int:
    """Печать случайной выборки карточек — ручная сверка (раздел 10 промта)."""
    conn, _ = _open(args)
    rows = conn.execute(
        """SELECT domain, url, title, brand, seller_article, manufacturer_article,
                  price, currency, availability, category, attributes_json
           FROM products ORDER BY RANDOM() LIMIT ?""",
        (args.count,),
    ).fetchall()
    for i, row in enumerate(rows, start=1):
        attrs = json.loads(row["attributes_json"] or "{}")
        print(f"--- {i}. {row['domain']} | {row['title']}")
        print(f"    url={row['url']}")
        print(f"    brand={row['brand']!r} sku={row['seller_article']!r} mpn={row['manufacturer_article']!r}")
        print(f"    price={row['price']} {row['currency']} availability={row['availability']}")
        print(f"    category={row['category']!r} attrs={len(attrs)}: {list(attrs.items())[:4]}")
    conn.close()
    return 0


def cmd_backup(args) -> int:
    conn, _ = _open(args)
    path = backup_db(conn, args.db, args.backup)
    print(f"Бэкап: {path} ({path.stat().st_size} байт)")
    conn.close()
    return 0


def _select(domains, names: str | None):
    if not names:
        return domains
    wanted = [n.strip() for n in names.split(",") if n.strip()]
    out = []
    for name in wanted:
        dc = get_domain(domains, name)
        if dc is None:
            print(f"!! домен {name} не найден в конфиге", file=sys.stderr)
            continue
        out.append(dc)
    return out


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="crawler", description="Сбор базы товарных карточек конкурентов")
    parser.add_argument("--db", default=DEFAULT_DB)
    parser.add_argument("--backup", default=None)
    parser.add_argument("--exports", default="exports")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="создать/восстановить БД")
    p_init.set_defaults(func=cmd_init)

    p_probe = sub.add_parser("probe", help="этап 0: проба доменов и сырые образцы")
    p_probe.add_argument("--domains", default=None)
    p_probe.add_argument("--samples", type=int, default=3)
    p_probe.add_argument("--out", default="data/samples")
    p_probe.set_defaults(func=cmd_probe)

    p_disc = sub.add_parser("discover", help="этапы A и B: sitemap + разделы")
    p_disc.add_argument("--domains", default=None)
    p_disc.add_argument("--skip-stage-b", action="store_true")
    p_disc.set_defaults(func=cmd_discover)

    p_ext = sub.add_parser("extract", help="этап C: извлечение карточек")
    p_ext.add_argument("--domains", default=None)
    p_ext.add_argument("--limit", type=int, default=None)
    p_ext.add_argument("--workers", type=int, default=None)
    p_ext.add_argument("--delay", type=float, default=None)
    p_ext.add_argument("--max-seconds", type=int, default=None)
    p_ext.add_argument("--warmup", action="store_true", help="разминочный батч")
    p_ext.set_defaults(func=cmd_extract)

    p_exp = sub.add_parser("export", help="выгрузки в exports/")
    p_exp.add_argument("--version", type=int, default=1)
    p_exp.add_argument("--next-step", default="")
    p_exp.set_defaults(func=cmd_export)

    p_status = sub.add_parser("status", help="счётчики по доменам")
    p_status.set_defaults(func=cmd_status)

    p_sample = sub.add_parser("sample", help="случайная выборка карточек для сверки")
    p_sample.add_argument("--count", type=int, default=10)
    p_sample.set_defaults(func=cmd_sample)

    p_backup = sub.add_parser("backup", help="checkpoint + gzip-бэкап БД")
    p_backup.set_defaults(func=cmd_backup)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if getattr(args, "backup", None) is None:
        args.backup = str(Path(args.db).with_suffix(".sqlite3.gz"))
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
