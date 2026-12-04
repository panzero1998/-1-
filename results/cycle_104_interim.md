# Цикл 104 — контрольная точка

**Дата:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1` · **База ветки:** `c9d1e35` · **HEAD перед циклом:** `e0ce021`.

Цикл 104 закрыт: обработаны ровно следующие 10 пар после цикла 103, выбранные командой `python3 tools/next_reserve_batch.py --limit 10 --json`. Внесены три новые прямые карточки DNS по двум парам; все отклонены, активных совпадений нет. Полные основания и ограничения — в [отчёте цикла 104](cycle_104_windowsill_greenhouse_adapter_flyswatter_report.md), три строки — в [CSV цикла](cycle_104_results.csv).

## Выбранные 10 пар

| № | SKU | Магазин | Исходное название | Исторических URL |
|---:|---:|---|---|---:|
| 1 | `82113368` | DNS | ПАРНИК ДЛЯ РАССАДЫ НА ПОДОКОН. 3 ПОЛКИ | 0 |
| 2 | `82113368` | Зелёный остров | ПАРНИК ДЛЯ РАССАДЫ НА ПОДОКОН. 3 ПОЛКИ | 0 |
| 3 | `82113368` | Палитра | ПАРНИК ДЛЯ РАССАДЫ НА ПОДОКОН. 3 ПОЛКИ | 3 |
| 4 | `82113368` | Технодром | ПАРНИК ДЛЯ РАССАДЫ НА ПОДОКОН. 3 ПОЛКИ | 0 |
| 5 | `82116652` | DNS | ПЕРЕХОДНИК ДЛЯ КРАНА 1/2 ЛАТ | 8 |
| 6 | `82116652` | Зелёный остров | ПЕРЕХОДНИК ДЛЯ КРАНА 1/2 ЛАТ | 0 |
| 7 | `82116652` | Палитра | ПЕРЕХОДНИК ДЛЯ КРАНА 1/2 ЛАТ | 8 |
| 8 | `82116652` | Технодром | ПЕРЕХОДНИК ДЛЯ КРАНА 1/2 ЛАТ | 8 |
| 9 | `82134916` | DNS | МУХОБОЙКА КЛИНТ КОЛОР | 0 |
| 10 | `82134916` | Зелёный остров | МУХОБОЙКА КЛИНТ КОЛОР | 4 |

Для каждой выбранной пары исходная ссылка — `https://lemanapro.ru/product/m-{SKU}`. Названия — из точной строки очереди/свежей таблицы. Прямые карточки исходников Лемана по трём SKU не загрузились; HTTP-коды и конечные URL неизвестны. Ошибки загрузки не означают отсутствия исходных товаров.

## История URL выбранных пар — не открывать повторно

Адреса нормализованы для сверки дублей. В сумме в истории было **31 URL**.

### `82113368 × Палитра` — 3 URL

- https://palitra-vl.ru?mark=00-00025039
- https://palitra-vl.ru?mark=00-00086125
- https://palitra-vl.ru?mark=00-00115297

### `82116652 × DNS` — 8 URL

- https://dns-shop.ru/product/23f8eab01bf3f22d
- https://dns-shop.ru/product/48a0b04ef5a1bb7c
- https://dns-shop.ru/product/4d49b0d9cfd25067
- https://dns-shop.ru/product/7ef9cdc77c52d4a0
- https://dns-shop.ru/product/89e3d1776ebc50a2
- https://dns-shop.ru/product/9eed71cc95df298a
- https://dns-shop.ru/product/ac184614689545d4
- https://dns-shop.ru/product/ccbdd07863fc2993

### `82116652 × Палитра` — 8 URL

- https://palitra-vl.ru?mark=00-00000917
- https://palitra-vl.ru?mark=00-00006575
- https://palitra-vl.ru?mark=00-00030464
- https://palitra-vl.ru?mark=00-00032554
- https://palitra-vl.ru?mark=00-00068046
- https://palitra-vl.ru?mark=00-00069490
- https://palitra-vl.ru?mark=f0009178
- https://palitra-vl.ru?mark=f0014439

### `82116652 × Технодром` — 8 URL

- https://tehnodrom.ru/catalog/detail/adapter_perekhodnik_1_2_3_4_vikhr
- https://tehnodrom.ru/catalog/detail/perehodnik_dlya_radiatora_1_kh_1_2_n_v_stal_levyy
- https://tehnodrom.ru/catalog/detail/perehodnik_dlya_radiatora_1_kh_1_2_n_v_stal_pravyy_
- https://tehnodrom.ru/catalog/detail/perehodnik_rgk_1_4_5_8
- https://tehnodrom.ru/catalog/detail/perehodnik_t_obraznyy_dlya_shlangov_1_2_1_2_1_2_tsangovoe_soedinenie_amigo
- https://tehnodrom.ru/catalog/detail/perehodnik_t_obraznyy_dlya_shlangov_1_2_1_2_3_4_tsangovoe_soedinenie_amigo
- https://tehnodrom.ru/catalog/detail/perehodnik_t_obraznyy_dlya_shlangov_1_2_3_4_3_4_tsangovoe_soedinenie_amigo
- https://tehnodrom.ru/catalog/detail/perehodnik_t_obraznyy_dlya_shlangov_3_4_3_4_3_4_tsangovoe_soedinenie_amigo

### `82134916 × Зелёный остров` — 4 URL

- https://zelenyjostrov.ru/catalogue/detail/kryshka_p_et_dlya_banok_kolor
- https://zelenyjostrov.ru/catalogue/detail/nabor_dlya_vody_kolor_pensil_7_predmetov
- https://zelenyjostrov.ru/catalogue/detail/nabor_dosok_razdelochnykh_kolor_3_sht
- https://zelenyjostrov.ru/catalogue/detail/sovok_klint

У остальных выбранных пар архивных URL не было.

## Новые URL цикла 104 — не повторять

### Записаны в результатах

1. `82116652 × DNS` — [Адаптер FIT 77458](https://www.dns-shop.ru/product/02d6588b5ffd3330/adapter-fit-77458/), код DNS `1254299`, внутренняя резьба 3/4″, продажи прекращены; «Отклонить».
2. `82116652 × DNS` — [Штуцер для шланга 1/2″ RTP 25151](https://www.dns-shop.ru/product/71db2a3aa1693330/stucer-dla-slanga-12-rtp-25151/), код DNS `8175005`, латунь никелированная, продажи прекращены; «Отклонить».
3. `82134916 × DNS` — [Мухобойка электрическая Rexant 70-0410](https://www.dns-shop.ru/product/16dde0b5944d3330/muhobojka-elektriceska-rexant-70-0410/), код DNS `1157099`, пластик, питание 2×AA, продажи прекращены; «Отклонить».

### Просмотрена, но не внесена как кандидат

- `82116652 × DNS` — [Распределитель РОСТОК 426377](https://www.dns-shop.ru/product/278857e95ffd3330/raspredelitel-rostok-426377-dla-soedinenia-slanga-s-rezbovym-kranom-12-12-mm/), код DNS `1254427`, пластиковый двухканальный садовый распределитель для шлангов с соединением к крану 3/4″, продажи прекращены. Другой вид изделия, не переходник смесителя с резьбовой конфигурацией M24/M22/1/2; в трёх строках результатов не включён.

## Неподтверждённые наводки и ограничения

- Поисковый сниппет Зелёного острова показывал «Мухобойка пластиковая Help 42 см» рядом с другой карточкой; прямой URL и отдельная карточка товара не проверены, поэтому кандидат не создан.
- Прямые попытки открыть страницы Палитры `https://palitra-vl.ru/?mark=00-00030930-perehodnik-korpus-izliv-dlya-smesitelya-frap` и `https://palitra-vl.ru/?mark=f0037899` завершились ошибкой. Первая — неподтверждённая подсказка FRAP F37; вторая — садовый адаптер 25–19 мм со старой индексной информацией, не целевая резьба.
- Страницы категорий Зелёного острова и результаты поиска по Технодрому не использовались как доказательство наличия или отсутствия товара. Нулевой результат, сниппет и недоступная карточка не превращаются в отрицательную строку.
- Целевые страницы Лемана для SKU `82113368`, `82116652` и `82134916` также не загрузились. Поисковые индексы использованы только для предварительной идентификации исходных характеристик и явно обозначены в [отчёте](cycle_104_windowsill_greenhouse_adapter_flyswatter_report.md).

## Состояние после пересборки

- `results/cycle_104_results.csv`: **3 строки**.
- `results/combined_results.csv`: **367 строк / 197 пар** (351 отказ, 7 подтверждений, 9 на проверке).
- `results/live_search_candidates.csv`: **171 строка**; `results/manual_observations.json`: **197 наблюдений**.
- `results/queue_coverage.csv`: **4671 пара**, из них 197 с кандидатными строками и 4474 без них.
- Выбранная десятка: две строки для `82116652 × DNS`, одна для `82134916 × DNS`; остальные восемь пар без новых строк.
- `python3 -m unittest discover -s tests -v`: **12/12**. `git -c core.whitespace=cr-at-eol diff --check` выполнен после обновления контрольной точки.
