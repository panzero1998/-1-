# Цикл 98 — контрольная точка (завершено)

**Выборка:** следующие ровно 10 пар из `python3 tools/next_reserve_batch.py --limit 10 --json` после цикла 97 · **Дата проверки:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`.

На старте после цикла 97 было 350 строк по 184 парам в `combined_results.csv`, 154 строки в `live_search_candidates.csv` и 180 наблюдений в `manual_observations.json`. Названия целей ниже взяты из очереди. Прямые карточки Лемана по четырём исходным SKU при открытии не загрузились; цены и наличие исходников не установлены.

## Выбранные пары

| № | SKU | Магазин | Исходное название | Исторических URL |
|---:|---|---|---|---:|
| 1 | `81975408` | DNS | GARDEX EXT. SUPER АЭРОЗОЛЬ НАСЕК. 150МЛ | 5 |
| 2 | `81975408` | Технодром | GARDEX EXT. SUPER АЭРОЗОЛЬ НАСЕК. 150МЛ | 7 уникальных |
| 3 | `81976641` | DNS | КАШПО ДЮНА D255ММ H 240ММ 8,5Л СЕРЫЙ | 0 |
| 4 | `81976641` | Палитра | КАШПО ДЮНА D255ММ H 240ММ 8,5Л СЕРЫЙ | 0 |
| 5 | `81976641` | Технодром | КАШПО ДЮНА D255ММ H 240ММ 8,5Л СЕРЫЙ | 0 |
| 6 | `81976644` | DNS | КАШПО ДЮНА D340ММ H 385ММ 9/19,5Л СЕРЫЙ | 0 |
| 7 | `81976644` | Палитра | КАШПО ДЮНА D340ММ H 385ММ 9/19,5Л СЕРЫЙ | 0 |
| 8 | `81976646` | DNS | КАШПО ДЮНА D340ММ H 630ММ 9/42Л КРЕМ | 0 |
| 9 | `81976646` | Палитра | КАШПО ДЮНА D340ММ H 630ММ 9/42Л КРЕМ | 0 |
| 10 | `81976646` | Технодром | КАШПО ДЮНА D340ММ H 630ММ 9/42Л КРЕМ | 0 |

Во всех десяти строках исходная ссылка из очереди — `https://lemanapro.ru/product/m-{SKU}`.

## История URL для точных пар SKU × магазин

Исторические ссылки не добавлялись повторно как новые строки. Для `81975408 × Технодром` в сыром журнале восемь записей, но одна карточка Gardex Family Sensitive продублирована, поэтому ниже семь различных URL.

### `81975408 × DNS` — 5 URL

- https://dns-shop.ru/product/5ba27b61a9a54795
- https://dns-shop.ru/product/68c24b62ebc23332
- https://dns-shop.ru/product/a3e2d9b538463332
- https://dns-shop.ru/product/b3a13d99256fd582
- https://dns-shop.ru/product/c987cc0b8c13d9cb

### `81975408 × Технодром` — 7 уникальных URL

- https://tehnodrom.ru/catalog/detail/aerozol_gardex_extreme_ot_vsekh_krovososushchikh_nasekomykh_i_kleshchey_150_ml
- https://tehnodrom.ru/catalog/detail/aerozol_gardex_naturin_super_sila_3v1_ot_komarov_kleshchey_i_moshki_150_ml
- https://tehnodrom.ru/catalog/detail/aerozol_ot_kleshchey_gardex_extreme_150_ml
- https://tehnodrom.ru/catalog/detail/aerozol_ot_komarov_gardex_family_sensitive_150_ml
- https://tehnodrom.ru/catalog/detail/element_pitaniya_gp_super_24ars_2sb4
- https://tehnodrom.ru/catalog/detail/element_pitaniya_gp_super_lr03_2bl
- https://tehnodrom.ru/catalog/detail/element_pitaniya_gp_super_lr03_4bl

Для восьми пар кашпо URL-история пуста. Все новые строки сверены с историей именно своей пары; ссылки и выводы для одного магазина не переносились на другие.

## Проверка и итог

- Прямые страницы исходников `https://lemanapro.ru/product/m-81975408`, `…/m-81976641`, `…/m-81976644` и `…/m-81976646` завершились общей ошибкой извлечения; HTTP-коды и конечные URL неизвестны.
- Добавлены две новые строки: прямая DNS-карточка OZZ-18 ULTRA (другой бренд/модель; продажи прекращены) и прямая карточка Технодрома кашпо Дюна 19,5 л кремовый для пары с целевым вариантом 42 л. Остальные пары без новых пригодных карточек остались без отрицательных строк.
- Подробные доказательства и ограничения — в [отчёте цикла 98](cycle_98_report.md); новые строки — в [CSV цикла](cycle_98_results.csv).

ARENA_CYCLE_DONE
