# Цикл 95 — контрольная точка (завершено)

**Выборка:** первые 10 доступных пар из `python3 tools/next_reserve_batch.py --limit 10 --json` после цикла 94 · **Дата начала:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`.

Названия и ссылки исходных товаров сверяются по очереди/handoff и свежему lookup по точному полю `SKU Лемана`. Прямые карточки Лемана не считаются проверенными, если fetch не открывается. Исторические URL ниже запрещены для повторного использования на соответствующей паре.

## Выбранные пары

| № | SKU | Магазин | Исходное название | Попыток в истории |
|---:|---|---|---|---:|
| 1 | `81951914` | Технодром | ОПОРА ТЕЛЕСКОП. D7,3ММ H70/120СМ | 6 |
| 2 | `81955191` | DNS | СОЕДИНИТЕЛЬ-КРЕСТОВИНА | 2 |
| 3 | `81955192` | DNS | ЗАТЕНЯЮЩАЯ СЕТКА, 1,5X20М | 0 |
| 4 | `81955192` | Зелёный остров | ЗАТЕНЯЮЩАЯ СЕТКА, 1,5X20М | 0 |
| 5 | `81955192` | Технодром | ЗАТЕНЯЮЩАЯ СЕТКА, 1,5X20М | 0 |
| 6 | `81959411` | DNS | МАНГАЛ ДАЧНЫЙ 3 | 0 |
| 7 | `81959411` | Зелёный остров | МАНГАЛ ДАЧНЫЙ 3 | 3 |
| 8 | `81959411` | Палитра | МАНГАЛ ДАЧНЫЙ 3 | 1 |
| 9 | `81959411` | Технодром | МАНГАЛ ДАЧНЫЙ 3 | 2 |
| 10 | `81966053` | DNS | СУЧКОРЕЗ 44СМ | 0 |

## Исторические URL, не использовать повторно на той же паре

### `81951914 × Технодром`
- https://www.tehnodrom.ru/catalog/detail/opora_h_10_sm_d_3_8_sm_stal_khrom/
- https://www.tehnodrom.ru/catalog/detail/nalichnik_vfd_atum_teleskop_70_kh_8_kh_2140_mm_dub_krasnyy_vertikalnyy/
- https://www.tehnodrom.ru/catalog/detail/opora_h_10_sm_d_3_8_sm_stal_alyuminiy_matovaya/
- https://www.tehnodrom.ru/catalog/detail/kronshteyn_dlya_rasshiritelnogo_baka_3_4_teleskop_180_290_t20_1/
- https://www.tehnodrom.ru/catalog/detail/opora_tech_krep_reguliruemaya_d_5_kh_2_7_sm_plastik_chernaya/
- https://www.tehnodrom.ru/catalog/detail/opora_skolzyashchaya_dlya_stropil_kucis_120/

### `81955191 × DNS`
- https://www.dns-shop.ru/product/40ceacdd55d4d667/krestovina-burokrat-dominus-crossdominus/
- https://www.dns-shop.ru/product/e388e38a32b917ce/soedinitelnaa-korobka-beha-kb-200/

### `81959411 × Зелёный остров`
- https://www.zelenyjostrov.ru/catalogue/detail/mangal_image_odnorazovyy_v_komplekte_s_uglem_i_reshetkoy_/
- https://www.zelenyjostrov.ru/catalogue/detail/mangal_skladnoy_35_x_27_x_20_sm_stal/
- https://www.zelenyjostrov.ru/catalogue/detail/mangal_diplomat_sledopyt_55_5_kh_30_6_kh_35_5_sm_2_mm_v_sumke

### `81959411 × Палитра`
- https://palitra-vl.ru/?mark=00-00006302-mangal-diplomat-palisad-41h28h12-5sm-6-shampurov

### `81959411 × Технодром`
- https://www.tehnodrom.ru/catalog/detail/mangal_boyscout_sbornyy_bez_shampurov_35_kh_25_kh_35_sm/
- https://www.tehnodrom.ru/catalog/detail/mangal_skladnoy_35_x_27_x_20_sm_stal/

## Ограничения цикла

1. Ровно 10 выбранных пар; не переносить решения между магазинами одного SKU.
2. Проверять прямые карточки магазинов и существенные характеристики. Сниппет, slug, архивная цена/остаток, редирект или недоступная страница не подтверждают живое предложение.
3. Явные расхождения назначения/модели/габаритов — «Отклонить»; нехватка данных — «Проверить в браузере». «Подтвердить» — только по живой карточке с достаточными совпадающими характеристиками и актуальным наличием.
4. Не повторять URL истории. Не создавать запись без нового конкретного кандидатного URL. Для пар без кандидатных строк отрицательные решения оставить только в итоговом отчёте.
5. Наблюдения для новых кандидатных URL вносить только в `results/manual_observations.json`, добавить соответствующие строки в `results/live_search_candidates.csv`, затем выполнить `python3 tools/rebuild_all.py`; итоговый CSV не править вручную.
