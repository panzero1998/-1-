# Цикл 96 — контрольная точка (завершено)

**Выборка:** первые 10 доступных пар из `python3 tools/next_reserve_batch.py --limit 10 --json` после цикла 95 · **Дата начала:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`.

Базовый срез перед циклом: `combined_results.csv` — 337 строк / 174 пары; `live_search_candidates.csv` — 141 строка; `manual_observations.json` — 167 записей; `queue_coverage.csv` — 4671 пара.

Названия исходников восстановлены точной выгрузкой по SKU, где она доступна, и очередью. Прямые страницы Лемана отдельно не считаются проверенными до успешного fetch. Индексные сниппеты служат только для идентификации цели, а не доказательством предложения, цены или наличия. Исторические URL ниже запрещены для повторного использования на соответствующей паре SKU × магазин.

## Выбранные пары

| № | SKU | Магазин | Исходное название | Попыток в истории |
|---:|---|---|---|---:|
| 1 | `81966203` | DNS | СТИМУЛЯТОР РОСТА ЯНТАРИН 100 МЛ | 0 |
| 2 | `81966203` | Зелёный остров | СТИМУЛЯТОР РОСТА ЯНТАРИН 100 МЛ | 4 |
| 3 | `81966203` | Палитра | СТИМУЛЯТОР РОСТА ЯНТАРИН 100 МЛ | 0 |
| 4 | `81966203` | Технодром | СТИМУЛЯТОР РОСТА ЯНТАРИН 100 МЛ | 2 |
| 5 | `81966206` | DNS | СР-ВО ДЛЯ ОБРАБ. ТЕР./ВОД.КОМАРОЕД100МЛ | 2 |
| 6 | `81966206` | Зелёный остров | СР-ВО ДЛЯ ОБРАБ. ТЕР./ВОД.КОМАРОЕД100МЛ | 4 |
| 7 | `81966206` | Палитра | СР-ВО ДЛЯ ОБРАБ. ТЕР./ВОД.КОМАРОЕД100МЛ | 0 |
| 8 | `81966206` | Технодром | СР-ВО ДЛЯ ОБРАБ. ТЕР./ВОД.КОМАРОЕД100МЛ | 4 |
| 9 | `81966315` | DNS | ПОДДОНЫ ДЛЯ БАРБЕКЮ NATERIAL A 34Х22Х3 | 0 |
| 10 | `81966315` | Зелёный остров | ПОДДОНЫ ДЛЯ БАРБЕКЮ NATERIAL A 34Х22Х3 | 8 |

## Идентификация целей — поисковый индекс, не прямая проверка исходной карточки

- `81966203`: карточка Лемана в индексе показывает «Стимулятор роста Янтарин 100 мл», бренд AVGUST; в индексе встречается состав янтарная кислота 5 г/л (водорастворимый концентрат). Региональные сниппеты дают разные цены; ни одна цена и ни одно наличие цели не считаются подтверждёнными.
- `81966206`: индекс показывает средство AVGUST «Комароед» для обработки территорий и водоёмов, 100 мл, концентрат 25% циперметрина. Это концентрат для разведения; сниппеты разных регионов содержат разные статусы/цены и не устанавливают наличие во Владивостоке.
- `81966315`: индексированное название — лоток для барбекю Naterial Alpha, 34×22×3 см, алюминий, серый, 5 шт. Сниппеты с ценами 390/400 ₽ противоречат друг другу; не переносить цену/наличие как текущие.

## Исторические URL, не использовать повторно на той же паре

### `81966203 × Зелёный остров`
- https://zelenyjostrov.ru/catalogue/detail/aktivator_rosta_i_tsveteniya_joy_dlya_komnatnykh_tsvetov_2_tabletki
- https://zelenyjostrov.ru/catalogue/detail/aktivator_rosta_i_tsveteniya_joy_dlya_orkhidey_2_tabletki
- https://zelenyjostrov.ru/catalogue/detail/stimulyator_joy_dlya_komnatnykh_tsvetov_garmoniya_rosta_60_ml_2_ampuly_po_30_ml_
- https://zelenyjostrov.ru/catalogue/detail/stimulyator_joy_dlya_komnatnykh_tsvetov_magiya_tsveteniya_60_ml_2_ampuly_po_30_ml_

### `81966203 × Технодром`
- https://tehnodrom.ru/catalog/detail/aktivator_rosta_i_tsveteniya_joy_dlya_orkhidey_2_tabletki
- https://tehnodrom.ru/catalog/detail/stimulyator_joy_dlya_komnatnykh_tsvetov_garmoniya_rosta_60_ml_2_ampuly_po_30_ml_

### `81966206 × DNS`
- https://dns-shop.ru/product/1901032e71ced582
- https://dns-shop.ru/product/743807496522d582

### `81966206 × Зелёный остров`
- https://zelenyjostrov.ru/catalogue/detail/filler_dlya_volos_estel_secrets_ultrauvlazhnenie_100_ml_
- https://zelenyjostrov.ru/catalogue/detail/krem_dlya_volos_estel_st_3d_normalnaya_fiksatsiya_100_ml
- https://zelenyjostrov.ru/catalogue/detail/syvorotka_dlya_volos_elseve_dlina_mechty_100_ml
- https://zelenyjostrov.ru/catalogue/detail/vosk_dlya_ukladki_volos_natura_siberica_ice_professional_100_ml

### `81966206 × Технодром`
- https://tehnodrom.ru/catalog/detail/adapter_dlya_bezrezbovykh_kranov_do_18mm_green_apple
- https://tehnodrom.ru/catalog/detail/pompa_dlya_vody_mp_u
- https://tehnodrom.ru/catalog/detail/remontnyy_nabor_dlya_sifona_rakoviny_1_1_2_1_1_4_mp
- https://tehnodrom.ru/catalog/detail/shlang_vozdushnyy_dlya_kompressora_armirovannyy_10m_vikhr

### `81966315 × Зелёный остров`
- https://zelenyjostrov.ru/catalogue/detail/korobka_dlya_podarkov_36_kh_27_kh_10_sm_
- https://zelenyjostrov.ru/catalogue/detail/kovrik_antiprigarnyy_teflonovyy_dlya_barbekyu_i_vypechki_40_kh_30_sm_chernyy
- https://zelenyjostrov.ru/catalogue/detail/meshochek_dlya_podarkov_novyy_god_23_kh_34_sm
- https://zelenyjostrov.ru/catalogue/detail/nabor_priborov_dlya_barbekyu_3_pr_lopatka_shchiptsy_vilka_33_24_33_sm_derevyannaya_ruchka_nerzh_stal
- https://zelenyjostrov.ru/catalogue/detail/paket_podarochnyy_dlya_tebya_31_kh_42_kh_12_sm_bumaga
- https://zelenyjostrov.ru/catalogue/detail/polka_dlya_obuvi_3_yarusa_65_kh_30_kh_56_sm
- https://zelenyjostrov.ru/catalogue/detail/reshetka_dlya_barbekyu_obemnaya_sledopyt_royal_40_kh30_kh_7_sm
- https://zelenyjostrov.ru/catalogue/detail/shchiptsy_dlya_barbekyu_34_sm_derevyannaya_ruchka_nerzh_stal

## Ограничения цикла

1. Ровно 10 выбранных пар; решения не переносить между магазинами одного SKU.
2. Проверять прямые карточки магазинов и существенные характеристики. Сниппет, slug, архивная цена/остаток, редирект или недоступная страница не подтверждают живое предложение.
3. Явные расхождения назначения/модели/габаритов — «Отклонить»; нехватка данных — «Проверить в браузере». «Подтвердить» — только по живой карточке с достаточными совпадающими характеристиками и актуальным наличием.
4. Не повторять URL истории. Не создавать запись без нового конкретного кандидатного URL. Для пар без кандидатных строк отрицательные решения оставить только в итоговом отчёте.
5. Наблюдения новых кандидатных URL вносить только в `results/manual_observations.json`, соответствующие строки — в `results/live_search_candidates.csv`; затем выполнить `python3 tools/rebuild_all.py`. `combined_results.csv` вручную не редактировать.

## Завершение цикла 96

Все десять выбранных пар проверены. Для семи пар зафиксировано 8 новых прямых карточек, все отклонены; точных совпадений нет. Для `81966203 × Палитра`, `81966206 × Зелёный остров` и `81966206 × Палитра` новых пригодных прямых карточек не подтверждено, отрицательные строки не создавались. Итог — [отчёт цикла](cycle_96_report.md) и [8 строк результата](cycle_96_results.csv).

### URL, проверенные/попытки открытия в цикле 96 — не повторять на той же паре

#### `81966203 × DNS`
- https://www.dns-shop.ru/product/e62af516b0683332/gel-dla-ukorenenia-biomaster-bioklon-4ml/

#### `81966203 × Зелёный остров`
- https://www.zelenyjostrov.ru/catalogue/detail/yantarnaya_kislota_joy_10_g/ — прямое извлечение не удалось.
- https://www.zelenyjostrov.ru/catalogue/detail/uskoritel_rosta_i_razvitiya_seda_dlya_orkhidey_10_g/

#### `81966203 × Палитра`
- https://palitra-vl.ru/?mark=00-00116805-regulyator-rosta-kornevin-lama-torf-10g-1-1-70-100 — прямое извлечение не удалось.

#### `81966203 × Технодром`
- https://www.tehnodrom.ru/catalog/detail/yantarnaya_kislota_joy_10_g/

#### `81966206 × DNS`
- https://www.dns-shop.ru/product/06b0dfcbeddad763/aerozol-ot-komarov-mosek-slepnej-mokrecov-ozz-18-ultra-150-ml/

#### `81966206 × Зелёный остров`
- https://www.zelenyjostrov.ru/catalogue/detail/preparat_dlya_obrabotki_territorii_ot_lichinok_komarov_i_mukh_fly_10_ml_joy/ — ранее попытка загрузки завершилась общей ошибкой; точный HTTP-код не установлен.
- https://www.zelenyjostrov.ru/catalogue/detail/kontsentrat_ot_kleshchey_gardex_dlya_zashchity_dachnogo_uchastka_50_ml/ — fetch не загрузил страницу.
- https://www.zelenyjostrov.ru/catalogue/detail/aerozol_ozz_universalnaya_zashchita_ot_letayushchikh_i_polzayushchikh_nasekomykh_200_ml/ — fetch не загрузил страницу.

#### `81966206 × Палитра`
- https://palitra-vl.ru/?mark=00-00109431-koncentrat-universalnyy-nadzor-ot-vseh-nasekomyh-50-ml-1-30sht — прямое извлечение не удалось.
- https://palitra-vl.ru/?d2=00-00017950-zaschita-ot-nasekomyh-i-vrediteley — категория не загрузилась.

#### `81966206 × Технодром`
- https://www.tehnodrom.ru/catalog/detail/aerozol_gardex_naturin_super_sila_3v1_ot_komarov_kleshchey_i_moshki_150_ml/

#### `81966315 × DNS`
- https://www.dns-shop.ru/product/dcda94a267293332/forma-dla-vypekania-tefal-easy-grip-j1627314-koricnevyj/

#### `81966315 × Зелёный остров`
- https://www.zelenyjostrov.ru/catalogue/detail/forma_dlya_zapekaniya_alyuminievaya_14_7_x_3_7_sm_6_sht/
- https://www.zelenyjostrov.ru/catalogue/detail/nabor_form_dlya_zapekaniya_alyuminievye_pryamougolnye_21_x_14_kh_h_3_7_sm_2_sht/
- https://www.zelenyjostrov.ru/catalogue/detail/folga_sayanskaya_gril_ekstra_prochnaya_i_plastichnaya_10_m_kh_29_sm_20_mikron/ — fetch завершился ошибкой HTTP 500, товар не использован как доказательство.
