# Цикл 93 — контрольная точка (в работе)

**Выборка:** 10 пар из резерва `next_reserve_batch.py --limit 10 --json` · **Дата начала:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`

Исходные названия и URL сверены по свежей таблице источников с точным SKU. Все десять пар проходят очередь; поиск и прямая проверка кандидатных карточек продолжаются. Не считать отсутствие карточки в карте доказательством отсутствия предложения. Не добавлять строк без реального нового URL; не повторять URL из истории по той же паре SKU × магазин. Публичная выдача и сторонние магазины — только справка, не предложения одного из четырёх конкурентов.

## Выбранные пары

| № | SKU × магазин | Исходное название | Попыток в истории |
|---:|---|---|---:|
| 1 | `80137527 × DNS` | СПРИНКЛЕР РОТОРНЫЙ S075D | 0 |
| 2 | `80137527 × Зелёный остров` | СПРИНКЛЕР РОТОРНЫЙ S075D | 0 |
| 3 | `80137527 × Палитра` | СПРИНКЛЕР РОТОРНЫЙ S075D | 0 |
| 4 | `80137527 × Технодром` | СПРИНКЛЕР РОТОРНЫЙ S075D | 0 |
| 5 | `81257011 × Зелёный остров` | НАСОС BESTWAY AIR HAMMER 19/48СМ | 5 |
| 6 | `81257011 × Палитра` | НАСОС BESTWAY AIR HAMMER 19/48СМ | 0 |
| 7 | `81257011 × Технодром` | НАСОС BESTWAY AIR HAMMER 19/48СМ | 0 |
| 8 | `81930403 × DNS` | КАРТРИДЖ ДЛЯ ФИЛЬТР НАСОСОВ 330 ГАЛ/ЧАС | 8 |
| 9 | `81930403 × Зелёный остров` | КАРТРИДЖ ДЛЯ ФИЛЬТР НАСОСОВ 330 ГАЛ/ЧАС | 3 |
| 10 | `81930403 × Палитра` | КАРТРИДЖ ДЛЯ ФИЛЬТР НАСОСОВ 330 ГАЛ/ЧАС | 5 |

## Исторические URL, запрещённые для повторного использования на этой паре

### `81257011 × Зелёный остров`

- https://www.zelenyjostrov.ru/catalogue/detail/nasos_nozhnoy_mekhanicheskiy_air_step_28_kh_19_sm/
- https://www.zelenyjostrov.ru/catalogue/detail/nasos_nozhnoy_air_step_13_sm_malyy/
- https://www.zelenyjostrov.ru/catalogue/detail/nasos_nozhnoy_malyy_air_step_23_kh_15_sm_/
- https://www.zelenyjostrov.ru/catalogue/detail/nasos_ruchnoy_s_khederom_27_sm/
- https://www.zelenyjostrov.ru/catalogue/detail/nasos_elektricheskiy_powertouch_3_nasadki_220v/

### `81930403 × DNS`

- https://www.dns-shop.ru/product/61eddf9ca3752ff4/fekalnyj-nasos-resanta-nf-24000l/
- https://www.dns-shop.ru/product/61eddf98a3752ff4/fekalnyj-nasos-resanta-nf-17000l/
- https://www.dns-shop.ru/product/45644a739f702ff4/poverhnostnyj-nasos-resanta-psn-3300c/
- https://www.dns-shop.ru/product/70bcd10a96e9d21a/poverhnostnyj-nasos-oasis-p-370v/
- https://www.dns-shop.ru/product/558fb76e04cd0326/skvazinnyj-nasos-oasis-sn-6039/
- https://www.dns-shop.ru/product/bef323f19877ed20/fekalnyj-nasos-finepower-sd23-06/
- https://www.dns-shop.ru/product/b5bfd2979872ed20/fekalnyj-nasos-finepower-sd23-05/
- https://www.dns-shop.ru/product/07421ebc9739c820/skvazinnyj-nasos-dzileks-vodomet-3d-5570/

### `81930403 × Зелёный остров`

- https://www.zelenyjostrov.ru/catalogue/detail/nasos_dlya_vakuumnykh_paketov_1/
- https://www.zelenyjostrov.ru/catalogue/detail/nasos_elektricheskiy_powertouch_3_nasadki_220v/
- https://www.zelenyjostrov.ru/catalogue/detail/matrats_naduvnoy_queen_size_203_kh_152_kh_22_sm_flok_nasos_2_podushki_zaplatki_do_300_kg/

### `81930403 × Палитра`

- https://palitra-vl.ru/?mark=00-00008022-opryskivatel-sadovyy-palisad-7l-s-nasosom-shlangom-razbryzgivatelem
- https://palitra-vl.ru/?mark=f0020094-membrana-50l-dlya-nasosnoy-stancii
- https://palitra-vl.ru/?mark=f0028404-membrana-24l-dlya-nasosnoy-stancii
- https://palitra-vl.ru/?mark=00-00008021-opryskivatel-sadovyy-palisad-2l-s-nasosom-i-klapanom
- https://palitra-vl.ru/?mark=00-00126305-nasosnaya-stanciya-al-ko-easy-hw-3000-inox-classic-650vt-3100l-chas-napor-35m-glubina-vsasyvaniya-8m-bak-17l-korpus-nasosa-nerzhaveyuschaya-stal

## Исходные спецификации для сверки

- **Rain S075D:** открыта страница производителя [Rain S075 D](https://www.rain.it/en/s075-d/). Это роторная выдвижная головка Rain; производитель указывает вход 3/4″ F, радиус 7,9–14,3 м, сектор 40–360° и рабочее давление 2–5 бар. В карточках конкурентов сверять именно модель D, резьбу и конструкцию, а не только слова «дождеватель/роторный».
- **Bestway Air Hammer 19/48 см:** извне найдено соответствие модели 62030, ручному двустороннему насосу для надувания/сдувания с гибким шлангом и переходниками. Сторонние карточки не будут приписываться магазинам очереди. Для решения сверять тип привода, длину 48 см, назначение для надувных изделий, бренд/модель и комплектность.
- **Картридж 330 гал/ч:** официальная документация Bestway и открытые справочные страницы связывают расход 330 gal/h с картриджем Type I / 58093; это помогает уточнить назначение, но не является подтверждением исходной карточки или предложения конкурента. Не считать любой картридж для водяного фильтра подходящим: нужны тип/размер, совместимость, комплектность и живая страница магазина.

## Ключевые ограничения

1. Архивные цены и остатки не выдавать за текущие; для подтверждения требуется открытая прямая карточка и явно актуальное наличие.
2. Явное несовпадение назначения, типа, модели, резьбы, размеров или комплектации — «Отклонить» с конкретной причиной; нехватка данных — «Проверить в браузере».
3. Отклонения в CSV/observations добавлять только для фактических новых карточек; для пар без кандидатной строки не создавать искусственные записи.
4. `combined_results.csv` не редактировать вручную; выполнить `python3 tools/rebuild_all.py` после внесения результатов, затем тесты, CSV/history QA и `git diff --check`.
