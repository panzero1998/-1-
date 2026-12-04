# Цикл 103 — контрольная точка

**Дата:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1` · **База текущей ветки:** `c9d1e35` · **HEAD перед началом цикла:** `c40b9de`.

Цикл 103 закрыт: обработаны ровно следующие 10 пар после цикла 102, выбранные командой `python3 tools/next_reserve_batch.py --limit 10 --json`. Добавлены пять новых прямых карточек DNS по двум парам; все отклонены, подтверждений нет. Подробные результаты, основания и ограничения — в [отчёте цикла 103](cycle_103_rodent_snow_brush_sprinkler_report.md), пять строк — в [CSV цикла](cycle_103_results.csv).

## Выбранные 10 пар

| № | SKU | Магазин | Исходное название | Исторических URL |
|---:|---:|---|---|---:|
| 1 | `82047504` | Зелёный остров | ОФФЛАЙН КЛЕЕВАЯ ЛОВУШКА ПЛАСТ. ОТ КРЫС | 6 |
| 2 | `82047504` | Палитра | ОФФЛАЙН КЛЕЕВАЯ ЛОВУШКА ПЛАСТ. ОТ КРЫС | 6 |
| 3 | `82047504` | Технодром | ОФФЛАЙН КЛЕЕВАЯ ЛОВУШКА ПЛАСТ. ОТ КРЫС | 3 |
| 4 | `82061469` | DNS | ЩЕТКА ДЛЯ СНЕГА СО СКРЕБ ТЕЛЕСКОП 900 ММ | 0 |
| 5 | `82061469` | Зелёный остров | ЩЕТКА ДЛЯ СНЕГА СО СКРЕБ ТЕЛЕСКОП 900 ММ | 8 |
| 6 | `82061469` | Технодром | ЩЕТКА ДЛЯ СНЕГА СО СКРЕБ ТЕЛЕСКОП 900 ММ | 8 |
| 7 | `82111324` | DNS | ДОЖДЕВАТЕЛЬ БУТТЭ ИМПУЛ НА КОЛЫШКЕ МЕТАЛ | 0 |
| 8 | `82111324` | Зелёный остров | ДОЖДЕВАТЕЛЬ БУТТЭ ИМПУЛ НА КОЛЫШКЕ МЕТАЛ | 0 |
| 9 | `82111324` | Палитра | ДОЖДЕВАТЕЛЬ БУТТЭ ИМПУЛ НА КОЛЫШКЕ МЕТАЛ | 2 |
| 10 | `82111324` | Технодром | ДОЖДЕВАТЕЛЬ БУТТЭ ИМПУЛ НА КОЛЫШКЕ МЕТАЛ | 0 |

Для каждой выбранной строки исходная ссылка — `https://lemanapro.ru/product/m-{SKU}`. Точные названия взяты из свежей таблицы по SKU × магазин. Прямые обращения к карточкам Лемана `82047504`, `82061469`, `82111324` завершились общей ошибкой извлечения; HTTP-коды и конечные URL неизвестны. Это не доказательство отсутствия исходных товаров.

## Исторические URL выбранных пар — не повторять

URL ниже приведены в нормализованном виде для проверки дублей. История и попытки сверены по каждой паре SKU × магазин отдельно.

### `82047504 × Зелёный остров` — 6 URL

- https://zelenyjostrov.ru/catalogue/detail/lovushka_dlya_tarakanov_raptor_kleevaya_
- https://zelenyjostrov.ru/catalogue/detail/lovushka_kleevaya_argus_ot_tarakanov_4_sht_domik_
- https://zelenyjostrov.ru/catalogue/detail/lovushka_kleevaya_mr_mouse_kartonnaya_ot_gryzunov_1_sht
- https://zelenyjostrov.ru/catalogue/detail/lovushka_kleevaya_nadzor_garden_dlya_vyyavleniya_i_otlova_belokrylki_v_teplitsakh_4_sht
- https://zelenyjostrov.ru/catalogue/detail/lovushka_kleevaya_nadzor_ot_nasekomykh_dlya_komnatnykh_tsvetov_12_sht
- https://zelenyjostrov.ru/catalogue/detail/lovushka_ot_tarakanov_i_muravev_argus_prof_kleevaya

### `82047504 × Палитра` — 6 URL

- https://palitra-vl.ru?mark=00-00068798
- https://palitra-vl.ru?mark=00-00090834
- https://palitra-vl.ru?mark=00-00090836
- https://palitra-vl.ru?mark=00-00092442
- https://palitra-vl.ru?mark=00-00109434
- https://palitra-vl.ru?mark=00-00109435

### `82047504 × Технодром` — 3 URL

- https://tehnodrom.ru/catalog/detail/lovushka_kleevaya_argus_ot_tarakanov_4_sht_domik_
- https://tehnodrom.ru/catalog/detail/lovushka_kleevaya_nadzor_ot_nasekomykh_dlya_komnatnykh_tsvetov_12_sht
- https://tehnodrom.ru/catalog/detail/lovushka_ot_tarakanov_i_muravev_argus_prof_kleevaya

### `82061469 × DNS` — 0 URL

- Исторических URL нет.

### `82061469 × Зелёный остров` — 8 URL

- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_mytya_okon_step_serebryanyy
- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_obuvi_troynaya_slt
- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_posudy_step_27_sm_nebesnyy
- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_snega_kolibriya_crystal_2_so_skrebkom_i_myagkoy_ruchkoy_44_sm
- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_snega_kolibriya_crystal_5_so_skrebkom_i_myagkoy_ruchkoy_62_sm
- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_snega_kolibriya_crystal_8_teleskopicheskaya_so_skrebkom
- https://zelenyjostrov.ru/catalogue/detail/shchetka_dlya_tela_stil_dvustoronnyaya_sinyaya
- https://zelenyjostrov.ru/catalogue/detail/shchetka_zubnaya_between_s_kosym_srezom_shchetinok_myagkaya

### `82061469 × Технодром` — 8 URL

- https://tehnodrom.ru/catalog/detail/shchetka_dlya_mytya_okon_step_serebryanyy
- https://tehnodrom.ru/catalog/detail/shchetka_dlya_snega_kolibriya_crystal_2_so_skrebkom_i_myagkoy_ruchkoy_44_sm
- https://tehnodrom.ru/catalog/detail/shchetka_dlya_snega_kolibriya_crystal_5_so_skrebkom_i_myagkoy_ruchkoy_62_sm
- https://tehnodrom.ru/catalog/detail/shchetka_dlya_snega_kolibriya_crystal_8_teleskopicheskaya_so_skrebkom
- https://tehnodrom.ru/catalog/detail/shchetka_dlya_tela_stil_dvustoronnyaya_36_kh_8_kh_3_sm_seraya
- https://tehnodrom.ru/catalog/detail/shchetka_skrebok_isky_dlya_uborki_snega_i_lda_40_sm
- https://tehnodrom.ru/catalog/detail/shchyetka_dlya_pola_bez_cherenka_arianna
- https://tehnodrom.ru/catalog/detail/shchyetka_dlya_pola_bez_cherenka_gloriya_shrober

### `82111324 × DNS` — 0 URL

- Исторических URL нет.

### `82111324 × Зелёный остров` — 0 URL

- Исторических URL нет.

### `82111324 × Палитра` — 2 URL

- https://palitra-vl.ru?mark=00-00007270
- https://palitra-vl.ru?mark=00-00044173

### `82111324 × Технодром` — 0 URL

- Исторических URL нет.

Всего для выбранной десятки в архиве было **33 URL**.

## Новые прямые URL цикла 103 — не повторять

1. `82061469 × DNS` — [Airline AB-R-02R](https://www.dns-shop.ru/product/a433e9275a9b3361/setka-skrebok-airline-ab-r-02r/), DNS `1030965`, 560 мм, без телескопической ручки, «Нет в наличии»; отклонён.
2. `82061469 × DNS` — [Goodyear WB-07](https://www.dns-shop.ru/product/3ec5d19f27d62ff2/setka-skrebok-goodyear-wb-07-plastik-130-mm/), DNS `5344240`, телескопическая щётка до 130 см, пластик, «Продажи прекращены»; отклонён.
3. `82111324 × DNS` — [Quattro Elementi 241-352](https://www.dns-shop.ru/product/68a99f3264813330/razbryzgivatel-quattro-elementi-241-352/), DNS `1256033`, импульсный, на штырь, ABS-пластик, «Продажи прекращены»; отклонён.
4. `82111324 × DNS` — [PALISAD 65412](https://www.dns-shop.ru/product/80e568dc64813330/razbryzgivatel-palisad-65412-300-m-korpus-latun-rezimov-1/), DNS `1256148`, латунный импульсный на пике, 300 м², «Продажи прекращены»; отклонён.
5. `82111324 × DNS` — [PALISAD 65415](https://www.dns-shop.ru/product/80e568d864813330/razbryzgivatel-palisad-100-m-korpus-plastik-rezimov-1-65415/), DNS `1256144`, импульсный, пластик, 100 м², установка на колышке не указана, «Продажи прекращены»; отклонён.

Иных строк для этих пяти URL не создавать. Решения относятся только к данным карточкам и не означают, что в DNS нет иных актуальных предложений. Прямая карточка [FRUT 402160](https://www.dns-shop.ru/product/68a99f1f64813330/razbryzgivatel-frut-402160/) также была просмотрена, но не внесена как кандидат: страница описывает многофункциональный разбрызгиватель-цветок с круговым/полосовым/секторным режимами без подтверждения импульсного механизма или колышка.

## Неподтверждённые поисковые сигналы и ограничения

- По `82061469 × Зелёный остров` сниппет страницы [iSky 40 см](https://www.zelenyjostrov.ru/catalogue/detail/shchetka_skrebok_isky_dlya_uborki_snega_i_lda_40_sm/) показывал код `T2324243`, 149 ₽ и наличие в четырёх магазинах. Прямой fetch карточки завершился ошибкой; эти цена, наличие и параметры не считаются прямой проверкой. Строка не добавлена.
- По `82047504 × Зелёный остров` выдача снова показывала Mr.Mouse-карточку с URL, уже присутствующим в истории этой пары; не открывали повторно.
- По `82047504 × Палитра` выдача снова показывала исторический mark `00-00068798`; прямую карточку не открывали и новой находкой не считали.
- Для остальных магазинов не получено новой прямой карточки, соответствующей типу и назначению цели. Результаты сторонних продавцов, производителей, категории и сниппеты не записывались как предложения целевых конкурентов.
- Ошибки fetch исходных страниц Лемана не содержат известного HTTP-кода или конечного URL и не являются отрицательным доказательством.

## Состояние после пересборки

- `combined_results.csv`: **364 строки / 195 пар** (348 «Отклонить», 7 «Подтвердить», 9 «Проверить в браузере»).
- `live_search_candidates.csv`: **168 строк**; `manual_observations.json`: **194 наблюдения**.
- `queue_coverage.csv`: **4671 пара**, 195 с кандидатными строками и 4476 без кандидатных строк.
- Для выбранной десятки: 5 строк по двум парам DNS; у остальных восьми пар новых строк нет.
- `python3 -m unittest discover -s tests -v`: **12/12**; `git -c core.whitespace=cr-at-eol diff --check` пройден.
