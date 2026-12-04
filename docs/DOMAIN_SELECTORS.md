# Таблица селекторов доменов (Этап 0 — проба 2026-12-03)

Проба выполнялась с раннера GitHub Actions (прямой доступ, без прокси).
Образцы сырого HTML лежат в `data/samples/` при сборе (в репозитории не
хранятся — генерируются заново командой `crawler probe`).

## Сводка по каналам доступа

| домен | главная | robots | sitemap | вердикт |
|---|---|---|---|---|
| stenova.ru | 200 | 200 | 8 файлов, 6998 URL (5618 под паттерном товара) | **прямой** ✅ |
| oboi-palitra.ru | 200 | 200 | 10 файлов, 13520 URL (10338 товарных) | **прямой** ✅ |
| oboideco.ru | 200 | 200 | 5 файлов, 5169 URL (4142 товарных) | **прямой** ✅ |
| karniz.ru | 200 | 200 | 1 файл, 7162 URL (6786 товарных) | **прямой** ✅ |
| 999111.ru | 200 | 200 | 7 файлов, 8881 URL (8124 товарных) | **прямой** ✅ |
| komus.ru | 503 | 503 | все 31 файл недоступны | **ждёт Firecrawl** ⏳ |
| leonardo.ru | 403 | 403 | недоступен (Cloudflare) | **ждёт Firecrawl / RU-IP** ⏳ |
| palitra-vl.ru | 403 | 403 | недоступен (nginx 403) | **ждёт RU-IP** ⏳ |
| climate-group.ru | 200 | 200 | пуст (JS-оболочка SPA) | **ждёт браузера/Firecrawl** ⏳ |

## Селекторы по доменам

### stenova.ru — JSON-LD `@type=Product` (источник №1)
* паттерн карточки: 3 уровня пути `/<бренд>/<коллекция>/<товар>/`, плюс
  `/laminat/<товар>/` и `/stenova-home/<раздел>/<товар>/`;
* разделы и товары смешаны по уровню, поэтому карточка подтверждается только
  JSON-LD `Product`; разделы уходят в `checked_nonproduct`;
* запасной селектор заголовка: `h1`.

### oboi-palitra.ru — microdata (JSON-LD нет)
* `itemprop=name` → название, `itemprop=brand` → бренд, `itemprop=description`,
  `itemprop=image`, `itemprop=availability` (`link[href]` → schema.org);
* `itemprop=price` у товаров «нет в наличии» пустой → цена NULL, наличие OutOfStock;
* артикул — из текста блока `.product-top__info-item` («/ Артикул PL71502-12»);
* характеристики — пара `.product-block__settings-block .label` → `.val`
  (13 шт. на карточку: способ производства, раппорт, стиль, основа, рулонов…);
* цену в CSS-виде не снимаем: общий селектор цены на этом сайте ловит
  цены из блоков рекомендаций.

### oboideco.ru — JSON-LD `@type=Product`
* `offers.price`, `offers.availability` (`BackOrder` → OutOfStock по правилу маппинга),
  `brand.name`, `name`, `description`, `image`;
* характеристики — `.characteristics__item` (пара `.characteristics__item-title` /
  `.characteristics__item-value`): страна производства, рисунок, размер,
  назначение, раппорт, материал, стиль (14 шт.);
* заголовок — `.oboi_top_block__title`, цена (запасной) — `.buy__price-description`;
* категория — из хлебных крошек, последняя крошка с кодом товара отбрасывается.

### karniz.ru — microdata
* `itemprop=name`, `itemprop=price` (+`priceCurrency`), `itemprop=availability`,
  `itemprop=sku`;
* характеристики — пара `.properties__title` → `.properties__value`
  (3 шт. на карточку: место назначения, цвет, рядность);
* заголовок — `#pagetitle`, категория — из `itemprop=category` и крошек.

### 999111.ru — JSON-LD `@type=Product`
* разведка от 2026-11-27 была неверна: schema.org-разметка **есть** —
  `name`, `sku` (артикул вида «УТ-00000880»), `offers.price`, `offers.availability`;
* характеристики подгружаются JavaScript («Загрузка...») и в статическом HTML
  отсутствуют → карточки будут без характеристик, это ограничение источника;
* заголовок — `h1`.

### Заблокированные домены
* **komus.ru** — антибот: 503 на всё. Нужен `FIRECRAWL_API_KEY` (≈1 кредит/URL,
  ≈10 req/min). Планировать объём батча заранее: sitemap содержит сотни тысяч URL.
* **leonardo.ru** — Cloudflare-челлендж. Firecrawl или RU residential IP.
  CAPTCHA не обходить.
* **palitra-vl.ru** — nginx 403 на всё с US-IP. Нужен RU-IP/residential.
* **climate-group.ru** — SPA-заглушка для ботов. Нужен настоящий браузер
  (headless) или Firecrawl, старт с `/shop`.
