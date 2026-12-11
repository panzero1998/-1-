# Карты конкурентов — отдел «Декор»

Верифицированная база товарных карточек сайтов-конкурентов: ссылка, название,
бренд, артикул, цена, наличие, категория и характеристики. База нужна, чтобы
сопоставлять наш ассортимент с ассортиментом конкурентов и находить прямые
ссылки на их товары.

Приоритет сбора: **точность > полнота > скорость**. Мусорная цена хуже
пропущенной карточки.

## Что внутри

```
crawler/            движок краулера
  config.py         домены, паттерны URL, лимиты
  db.py             схема SQLite, PRAGMA, бэкап .gz, автовосстановление
  http_client.py    ретраи только на транзиентных ошибках, паузы, прокси
  sitemap.py        рекурсивный обход sitemap index / urlset / .gz
  extract.py        JSON-LD → microdata → CSS → текст; фильтры цены и отзывов
  pipeline.py       этапы A (sitemap), B (разделы/пагинация), C (извлечение)
  export.py         NIGHT_STATUS.txt, products_full.csv, product_attributes.jsonl и др.
  drive.py          план выгрузки в Drive: строго последовательно, пауза >= 16 c
  probe.py          этап 0: проба домена, сырые HTML-образцы, кандидаты селекторов
config/domains.json  9 доменов-конкурентов: паттерны карточек, каналы доступа
config/settings.json лимиты прогона
tests/              юнит-тесты правил разбора (цена, отзывы, sanity-фильтр)
data/               база (crawler_master.sqlite3) и её .gz-бэкап
exports/            выгрузки: NIGHT_STATUS.txt, products_full.csv, ...
docs/RUNBOOK.md     методика, грабли и порядок эксплуатации
```

## Домены-конкуренты (отдел «Декор»)

| домен | что собираем | канал доступа |
|---|---|---|
| stenova.ru | обои, ламинат, товары для дома (Bitrix) | прямой |
| oboi-palitra.ru | обои фабрики PALITRA (Bitrix) | прямой |
| komus.ru | широкий ассортимент, в т.ч. декор | Firecrawl (антибот) |
| oboideco.ru | обои/декор (Bitrix, 4 уровня пути) | прямой |
| karniz.ru | карнизы и текстиль (microdata) | прямой |
| leonardo.ru | премиальный декор | Firecrawl / RU-IP (Cloudflare) |
| palitra-vl.ru | обои | ждёт RU-IP (403 с US-IP) |
| 999111.ru | строительные и отделочные товары | прямой, без schema.org |
| climate-group.ru | климатическое оборудование | Firecrawl / браузер (JS-заглушка) |

## Быстрый старт

```bash
pip install -r requirements.txt

python -m crawler.cli init                       # создать/восстановить БД
python -m crawler.cli probe --samples 2          # этап 0: проба доменов
python -m crawler.cli discover                   # этапы A+B: sitemap и разделы
python -m crawler.cli extract --limit 1200 --max-seconds 300   # этап C
python -m crawler.cli export --version 1         # выгрузки
python -m crawler.cli backup                     # checkpoint + .gz
python -m crawler.cli status                    # счётчики по доменам
```

Этапы выполняются через `.github/workflows/crawl.yml` (Actions).
Первый запуск читает исходный snapshot из `data/dekor-crawl` только для чтения;
результат хранится в run artifact `decor-crawl-<run_id>` на 30 дней.
Для продолжения укажите `restore_run_id` успешного предыдущего запуска.
`stage=sample` выполняет ограниченный сбор 5–10 попыток для свежей ручной выборки;
обычный `stage=crawl` требует ручной проверки и `manual_check_confirmed=yes`.
Только по прямому указанию пользователя его можно запустить с
`manual_review_waived_by_user=yes`, не выдавая это за выполненную проверку.
Текущий `NIGHT_STATUS` и sample для ручной сверки публикуются в GitHub check `decor-crawler sample #<run_id>`.
Workflow не переключает ветки и не отправляет изменения в другую ветку.

## Правила разбора карточки

1. Товарные URL отбираются по регулярному выражению из `config/domains.json`;
   `/reviews`, `/blog/`, `/news/`, `/help/` и прочие исключаются **до** парсинга —
   на страницах отзывов тоже лежит валидный JSON-LD `Product`.
2. Источники данных по приоритету: JSON-LD `@type=Product` → schema.org
   microdata → точечные CSS-селекторы основного блока → текстовый fallback.
3. Цена берётся **только** из основного блока карточки. Общий селектор вида
   `[class*='price']` запрещён — он собирает цены из блоков «рекомендуемые».
4. Sanity-фильтр: `price < 10` → цены нет (`price = NULL`, `availability = OutOfStock`).
5. Наличие: `InStock → InStock`, всё остальное → `OutOfStock`.
6. Карточка считается товаром, только если URL совпал с паттерном **и** найден
   JSON-LD Product **или** набор маркеров (h1 + цена/наличие + артикул).

## Состояния URL

`discovered` → `verified` → `extracted` | `checked_nonproduct` | `duplicate` | `error`.
У каждого URL должно быть терминальное состояние; «домен завершён», когда в
очереди не осталось `discovered` товарных URL.

## Выгрузки

`exports/` содержит `NIGHT_STATUS.txt` (сводный отчёт), `products_full.csv`
(все поля карточек), `product_attributes.jsonl` (по одной строке на
характеристику), `verified_product_urls.csv`, `categories.csv.gz`,
`crawl_progress.csv`, `crawl_errors.csv`. Файлы выгружаются в Google Drive
строго последовательно, с паузой не менее 16 секунд между загрузками.
