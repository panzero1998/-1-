# Цикл 105 — контрольная точка

**Дата:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1` · **База ветки:** `c9d1e35` · **HEAD перед циклом:** `929e4a3`.

Цикл 105 закрыт: обработаны ровно следующие 10 пар после цикла 104, выбранные `python3 tools/next_reserve_batch.py --limit 10 --json` до внесения результатов. Добавлены шесть новых прямых карточек по двум парам: пять DNS для `82145043 × DNS`, одна Технодрома для `82145047 × Технодром`; все шесть отклонены. Остальные восемь пар не получили новых строк. Полный разбор, параметры, статусы, источники и ограничения — в [отчёте цикла 105](cycle_105_balcony_holder_flyswatter_pruning_report.md); шесть строк — в [CSV цикла](cycle_105_results.csv).

## Выбранные 10 пар

| № | SKU | Магазин | Исходное название | Исторических URL |
|---:|---:|---|---|---:|
| 1 | `82134916` | Палитра | МУХОБОЙКА КЛИНТ КОЛОР | 0 |
| 2 | `82134916` | Технодром | МУХОБОЙКА КЛИНТ КОЛОР | 1 |
| 3 | `82138278` | DNS | УНИВЕРСАЛЬНЫЙ ДЕРЖАТЕЛЬ ДЛЯ БАЛ ЯЩИКА | 8 |
| 4 | `82138278` | Зелёный остров | УНИВЕРСАЛЬНЫЙ ДЕРЖАТЕЛЬ ДЛЯ БАЛ ЯЩИКА | 10 |
| 5 | `82138278` | Палитра | УНИВЕРСАЛЬНЫЙ ДЕРЖАТЕЛЬ ДЛЯ БАЛ ЯЩИКА | 8 |
| 6 | `82138278` | Технодром | УНИВЕРСАЛЬНЫЙ ДЕРЖАТЕЛЬ ДЛЯ БАЛ ЯЩИКА | 8 |
| 7 | `82145043` | DNS | СЕКАТОР САДОВЫЙ УСИЛЕННЫЙ | 6 |
| 8 | `82145047` | DNS | НОЖНИЦЫ САДОВЫЕ ОБЛЕГЧЕННЫЕ | 8 |
| 9 | `82145047` | Технодром | НОЖНИЦЫ САДОВЫЕ ОБЛЕГЧЕННЫЕ | 0 |
| 10 | `82145051` | DNS | ПЛОДОСБОРНИК С АЛЮМ.ТЕЛЕСКОП.РУЧ.3,75М | 0 |

Для каждой пары исходная ссылка из очереди — `https://lemanapro.ru/product/m-{SKU}`. Названия взяты из свежей очереди/таблицы. История ниже — набор нормализованных адресов, уже присутствовавших для точной пары SKU × магазин до цикла. Эти URL повторно не открывать и не добавлять.

## Исторические URL — не повторять

Всего в истории выбранной десятки было **49 URL**.

### `82134916 × Палитра` — 0 URL

Исторических адресов нет.

### `82134916 × Технодром` — 1 URL

- https://tehnodrom.ru/catalog/detail/sovok_klint

### `82138278 × DNS` — 8 URL

- https://dns-shop.ru/product/33399dc7fbdbd763
- https://dns-shop.ru/product/3c41a47245f4a4ed
- https://dns-shop.ru/product/569d78c97965d0a4
- https://dns-shop.ru/product/694c34c6fbdbd763
- https://dns-shop.ru/product/91c9d72b383a3330
- https://dns-shop.ru/product/9cdaec7bfbdbd763
- https://dns-shop.ru/product/d0f19cff8da74a2c
- https://dns-shop.ru/product/dac62c7056e170de

### `82138278 × Зелёный остров` — 10 URL

- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_luka_10_5_sm
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_orkhidey_60_sm
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_orkhidey_vyun_h_61_sm
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_polotentsa_prime_koltso
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_tualetnoy_bumagi
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_tualetnoy_bumagi_prime_bez_kryshki
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_zubnykh_shchetok_2_sht_4_2_kh_7_3_sm
- https://zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_zubnykh_shchetok_smayl_4_sht
- https://zelenyjostrov.ru/catalogue/detail/grunt_mechta_botanika_premium_universalnyy_5_l
- https://zelenyjostrov.ru/catalogue/detail/grunt_pitatelnyy_plodorodie_primorya_universalnyy_25_l

### `82138278 × Палитра` — 8 URL

- https://palitra-vl.ru?mark=00-00036446
- https://palitra-vl.ru?mark=00-00069541
- https://palitra-vl.ru?mark=00-00103811
- https://palitra-vl.ru?mark=00-00109346
- https://palitra-vl.ru?mark=00-00111799
- https://palitra-vl.ru?mark=00-00113709
- https://palitra-vl.ru?mark=00-00119765
- https://palitra-vl.ru?mark=00-00128231

### `82138278 × Технодром` — 8 URL

- https://tehnodrom.ru/catalog/detail/derzhatel_dlya_dusha_voda_nepovorotnyy_chernyy
- https://tehnodrom.ru/catalog/detail/derzhatel_dlya_khraneniya_shlanga_nastennyy
- https://tehnodrom.ru/catalog/detail/derzhatel_dlya_orkhidey_60_sm
- https://tehnodrom.ru/catalog/detail/derzhatel_dlya_orkhidey_vyun_h_61_sm
- https://tehnodrom.ru/catalog/detail/derzhatel_dlya_shestigrannikov
- https://tehnodrom.ru/catalog/detail/derzhatel_dlya_shlanga_25kh10_5sm
- https://tehnodrom.ru/catalog/detail/derzhatel_universalnyy_d100_125_150_160
- https://tehnodrom.ru/catalog/detail/dozhdevik_universalnyy_120_sm_v_assortimente

### `82145043 × DNS` — 6 URL

- https://dns-shop.ru/product/51f89f2e99e5d0a4
- https://dns-shop.ru/product/53084f62a6de92dd
- https://dns-shop.ru/product/6ffc0e34f2c2a1a6
- https://dns-shop.ru/product/7327ee66937cd21a
- https://dns-shop.ru/product/ad3050377de0a692
- https://dns-shop.ru/product/e4331712af08d0a4

### `82145047 × DNS` — 8 URL

- https://dns-shop.ru/product/1adc149eeb05ed20
- https://dns-shop.ru/product/3eb83545bc769838
- https://dns-shop.ru/product/7e4094160a03d9cb
- https://dns-shop.ru/product/7ee9b040e18fed20
- https://dns-shop.ru/product/8f2103492b163330
- https://dns-shop.ru/product/8f21034a2b163330
- https://dns-shop.ru/product/e1945a2aba67ed20
- https://dns-shop.ru/product/ec381ec6997b3330

### `82145047 × Технодром` — 0 URL

Исторических адресов нет.

### `82145051 × DNS` — 0 URL

Исторических адресов нет.

## Новые URL цикла 105 — не повторять

1. `82145043 × DNS` — https://www.dns-shop.ru/product/2248379fff7e96d9/sekator-green-boom-yh-658979/ — Green Boom YH-658979, код 9466828, цена 699 ₽, продаёт ООО «МТЛК», максимум реза 25 мм; «Отклонить».
2. `82145043 × DNS` — https://www.dns-shop.ru/product/e7ff2132952333e6/sekator-green-boom-yh-658691/ — Green Boom YH-658691, код 9466826, цена 589 ₽, продаёт ООО «МТЛК», максимум реза 18 мм; «Отклонить».
3. `82145043 × DNS` — https://www.dns-shop.ru/product/14e4e36cc6994699/sekator-litoj-kontaktnyj-1272-green-apple/ — Green Apple GTAS72-005, код 6671598, максимум 18 мм, «Продажи прекращены»; «Отклонить».
4. `82145043 × DNS` — https://www.dns-shop.ru/product/e8a9449eda8f3330/sekator-green-apple-gtbs72-004-litoj-ploskostnoj-1272/ — Green Apple GTBS72-004, код 1046601, максимум 18 мм, «Продажи прекращены»; «Отклонить».
5. `82145043 × DNS` — https://www.dns-shop.ru/product/1592789ee6467aca/sekator-fiskars-solid-m-p321/ — Fiskars Solid M P321, код 9441080, максимум 20 мм, «Нет в наличии»; «Отклонить».
6. `82145047 × Технодром` — https://www.tehnodrom.ru/catalog/detail/sekator_tsvetochnyy_150_mm_metallicheskie_obrezinennye_rukoyatki_luxe_palisad/ — Palisad LUXE 60500, код Т2233374, 15 см, масса 0,4 кг, 1 099 ₽, наличие в одном магазине Владивостока; «Отклонить».

Просмотренная, но не внесённая как кандидатная карточка: страница категории Палитры `https://palitra-vl.ru/?d2=00-00017950-zaschita-ot-nasekomyh-i-vrediteley` (поисковый результат с ценовым срезом 18.02.2025) показывает телескопическую мухобойку 15 см, артикул 4329728. Отдельная прямая карточка и актуальное наличие не установлены; категорийная строка не является карточкой товара и в CSV/JSON не добавлялась.

## Состояние после пересборки

- `results/cycle_105_results.csv`: **6 строк / 18 столбцов**, все «Отклонить».
- `results/combined_results.csv`: **373 строки / 199 пар** (357 отказов, 7 подтверждений, 9 на проверке).
- `results/live_search_candidates.csv`: **177 строк**; `results/manual_observations.json`: **203 наблюдения**.
- `results/queue_coverage.csv`: **4671 пара**, 199 с кандидатными строками и 4472 без них.
- `python3 -m unittest discover -s tests -q`: **12/12** пройдено; URL novelty и связь новых строк с ручными наблюдениями проверены. `git -c core.whitespace=cr-at-eol diff --check` пройдено.
