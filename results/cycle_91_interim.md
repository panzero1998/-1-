# Цикл 91 — контрольная точка (завершён)

**Дата:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`
**Статус:** проверены все 10 выбранных пар; итоги — 0 «Подтвердить», 4 «Отклонить», 6 «Проверить в браузере». Штатная пересборка и 12 тестов пройдены. Итоговый отчёт: [cycle_91_pool_thermometers_cartridge_grill_report.md](cycle_91_pool_thermometers_cartridge_grill_report.md). CSV кандидатных результатов: [cycle_91_results.csv](cycle_91_results.csv).

## Задание и правила

Продолжение задачи из `google_drive/LEMANA_ARENA_HANDOFF_2026-11-28.zip` (`00_ЗАДАНИЕ_АРЕНЕ_И_НАШИ_ПРАВИЛА.txt`). Охват — DNS, Технодром, Зелёный остров и Палитра, а также открытый веб для поиска. История/индексы/архивы — только подсказки, не доказательство текущего наличия или цены; подтверждать — только новой прямой карточкой целевого магазина с достаточными характеристиками и актуальностью. Ozon/WB — справка, не ссылки прайсера; Яндекс Маркет исключён. Не переоткрывать URL из истории для той же пары SKU × магазин. Вердикты: только «Подтвердить», «Отклонить», «Проверить в браузере». Не переносить решения между магазинами одного SKU. Не добавлять отрицательные observations без строк-кандидатов и не редактировать `combined_results.csv` напрямую.

## Выбранные пары

`python3 tools/next_reserve_batch.py --limit 10 --json` вернул эти первые 10 пар резерва. Перед началом цикла по каждой проверено: 0 строк в `live_search_candidates.csv`, 0 строк в `combined_results.csv`, 0 связанных observations.

| № | SKU × магазин | Товар из очереди | Попыток/исторических URL |
|---:|---|---|---:|
| 1 | `18878938 × Технодром` | ЗАЖИМ САДОВЫЙ, 10-12 ММ | 5 |
| 2 | `35785953 × DNS` | ТЕРМОМЕТР ПЛАВАЮЩИЙ | 4 |
| 3 | `35785953 × Зелёный остров` | ТЕРМОМЕТР ПЛАВАЮЩИЙ | 6 |
| 4 | `35785953 × Палитра` | ТЕРМОМЕТР ПЛАВАЮЩИЙ | 11 |
| 5 | `35785953 × Технодром` | ТЕРМОМЕТР ПЛАВАЮЩИЙ | 1 |
| 6 | `35785981 × Зелёный остров` | КАРТРИДЖ ДЛЯ ФИЛЬТРА 10,6 Х 20,3 СМ | 8 |
| 7 | `35785981 × Палитра` | КАРТРИДЖ ДЛЯ ФИЛЬТРА 10,6 Х 20,3 СМ | 8 |
| 8 | `35785981 × Технодром` | КАРТРИДЖ ДЛЯ ФИЛЬТРА 10,6 Х 20,3 СМ | 8 |
| 9 | `80062402 × DNS` | РЕШЕТКА ДЛЯ БАРБЕКЮ 41,5Х24 | 0 |
| 10 | `80062402 × Зелёный остров` | РЕШЕТКА ДЛЯ БАРБЕКЮ 41,5Х24 | 5 |

## Исключение повтора для пары №1 — использовать найденную ранее прямую карточку, не открывать снова

Во время цикла 90 вне его выбранной десятки уже была напрямую открыта карточка Технодрома [зажимы для подвязки растений Amigo, Ø26 мм, 10 шт.](https://www.tehnodrom.ru/catalog/detail/zazhimy_dlya_podvyazki_rasteniy_f26mm_10sht_upak/). Зафиксированы: код T2241860, ABS, 139 ₽, наличие в 1 магазине. Это не одна из 5 ссылок исторического CSV, но URL уже был открыт; не делать повторный fetch. Товар Ø26 мм и для подвязки растений не совпадает с исходным зажимом для парниковых дуг 10–12 мм. Не переносить это решение на другие магазины. Использовать эту зафиксированную проверку при оценке пары №1.

## URL из истории, которые запрещено переоткрывать

Ниже список из handoff-истории для каждой пары из десятки. URL приводятся только для контроля дублей; не загружать их снова.

### `18878938 × Технодром` (5 исторических URL)
- `https://www.tehnodrom.ru/catalog/detail/zazhim_dlya_plyenki_k_dugam_parnika_12mm_20_sht_upak/`
- `https://www.tehnodrom.ru/catalog/detail/zazhim_dlya_plyenki_k_dugam_parnika_20mm_10_sht_upak/`
- `https://www.tehnodrom.ru/catalog/detail/soedinitelnyy_izoliruyushchiy_zazhim_siz_1_3_17mm2_seryy_10sht_upak_stekker/`
- `https://www.tehnodrom.ru/catalog/detail/soedinitelnyy_izoliruyushchiy_zazhim_siz_2_1_3_75mm2_siniy_10sht_upak_stekker/`
- `https://www.tehnodrom.ru/catalog/detail/soedinitelnyy_izoliruyushchiy_zazhim_siz_5_3_17mm2_krasnyy_10sht_upak_stekker/`

### `35785953 × DNS` (4 исторических URL)
- `https://www.dns-shop.ru/product/caf5c578c53fa048/infrakrasnyj-termometr-deli-dl333380/`
- `https://www.dns-shop.ru/product/9788b951a8ad36f0/infrakrasnyj-termometr-uni-t-a63/`
- `https://www.dns-shop.ru/product/a76e6afdca6d3e75/infrakrasnyj-termometr-deli-dl333550/`
- `https://www.dns-shop.ru/product/df4141da3c455ea8/infrakrasnyj-termometr-deli-dl333380a/`

### `35785953 × Зелёный остров` (6 исторических URL)
- `https://www.zelenyjostrov.ru/catalogue/detail/termometr_ulichnyy_spirtovoy/`
- `https://www.zelenyjostrov.ru/catalogue/detail/termometr_dlya_dukhovoy_pechi_vetta_nerzhaveyushchaya_stal/`
- `https://www.zelenyjostrov.ru/catalogue/detail/termometr_komnatnyy_tsvetok_v_blistere_10_50_plastik/`
- `https://www.zelenyjostrov.ru/catalogue/detail/termometr_fissman_universalnyy_elektronnyy_50_300_c/`
- `https://www.zelenyjostrov.ru/catalogue/detail/termometr_dlya_bani_i_sauny_listya_14_x_14_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/termometr_dlya_sauny_banshchik_23_kh_10_kh_3_sm/`

### `35785953 × Палитра` (11 исторических URL)
- `https://palitra-vl.ru/?mark=00-00117650-termometr-bannyy-listyad14sm-derevo`
- `https://palitra-vl.ru/?mark=00-00114237-termometr-bannaya-stanciya-2v1-termometr-gigrometr`
- `https://palitra-vl.ru/?mark=00-00111783-termometr-bannyy-pechka-termotablichka-i-pesoch-chasy`
- `https://palitra-vl.ru/?mark=00-00069995-termometr-bannyy-banya-derevo`
- `https://palitra-vl.ru/?mark=00-00117629-termometr-bannyy-parilochka17h16sm-derevo`
- `https://palitra-vl.ru/?mark=00-00117631-termometr-bannyy-udovolstvied16sm-derevo`
- `https://palitra-vl.ru/?mark=00-00030720-termometr-bannyy-spirtovoy-19-sm-derevo`
- `https://palitra-vl.ru/?mark=00-00117627-termometr-bannyy-s-pesochnymi-chasami-15-min-dom-28h14sm-derevo`
- `https://palitra-vl.ru/?mark=00-00104347-termometr-bannyy-tbs-41-140-derevo`
- `https://palitra-vl.ru/?mark=00-00117628-termometr-bannyy-banschik-25-5h12-5sm-derevo`
- `https://palitra-vl.ru/?mark=00-00126434-termometr-dlya-basseyna-vodnyy-tbv-2b-1-10`

### `35785953 × Технодром` (1 исторических URL)
- `https://www.tehnodrom.ru/catalog/detail/kompas_svistok_sledopyt_termometr_s_lupoy/`

### `35785981 × Зелёный остров` (8 исторических URL)
- `https://www.zelenyjostrov.ru/catalogue/detail/forma_dlya_lda_kubik_6_yacheek_16_kh_11_kh_4_8_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/derzhatel_dlya_luka_10_5_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/shchetka_rascheska_dlya_shersti_14_kh_6_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/forma_dlya_lda_26_kh_10_sm_12_yacheek_silikon/`
- `https://www.zelenyjostrov.ru/catalogue/detail/kastryulya_dlya_svch_madzhiko_3_l/`
- `https://www.zelenyjostrov.ru/catalogue/detail/poglotitel_zapakha_dlya_kholodilnika_breesal_smennyy_kartridzh_80_g/`
- `https://www.zelenyjostrov.ru/catalogue/detail/yashchik_dlya_tsvetov_izyuminka_6_l_34_5_kh_14_5_kh_14_5_sm_belyy_/`
- `https://www.zelenyjostrov.ru/catalogue/detail/meshki_dlya_musora_only_one_s_zatyazhkami_60_l_10_sht_/`

### `35785981 × Палитра` (8 исторических URL)
- `https://palitra-vl.ru/?mark=00-00013271-kartridzh-ita-filter-cto-10-karbon-blok-10`
- `https://palitra-vl.ru/?mark=00-00013270-kartridzh-ita-filter-gac-10-granulirovannyy-ugol-10`
- `https://palitra-vl.ru/?mark=00-00013269-kartridzh-ita-filter-fe-antizhelezo-10`
- `https://palitra-vl.ru/?mark=00-00009107-kartridzh-dlya-smesitelya-35mm-frap`
- `https://palitra-vl.ru/?mark=00-00013273-kartridzh-ita-filter-cation-anion-10-10`
- `https://palitra-vl.ru/?mark=00-00119248-kartridzh-ita-filter-ps-10-10-10mkm`
- `https://palitra-vl.ru/?mark=00-00013274-kartridzh-ita-filter-spun-ca-10`
- `https://palitra-vl.ru/?mark=00-00009108-kartridzh-dlya-smesitelya-35mm-frap-vysokiy`

### `35785981 × Технодром` (8 исторических URL)
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_iz_vspen_p_p_dlya_mekhanich_ochistki_vody_10_20mkm_ps_1020_s_un_unicorn/`
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_dlya_udaleniya_zheleza_fcfe_10/`
- `https://www.tehnodrom.ru/catalog/detail/koltsa_dlya_shtor_10_sht/`
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_dlya_smesitelya_35_mm_keramicheskiy/`
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_s_ionoobmennoy_smoloy_fcst_10_unicorn/`
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_dlya_smesitelya_pryamogo_podklyucheniya_latunnaya_rezba_35mm_crt35ff_esko/`
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_iz_skorlupy_kokosovykh_orekhov_fcb_10/`
- `https://www.tehnodrom.ru/catalog/detail/kartridzh_ugolnyy_briket_fcbl_unicorn_slim_10/`

### `80062402 × DNS` (0 исторических URL)
- Исторических URL нет.

### `80062402 × Зелёный остров` (5 исторических URL)
- `https://www.zelenyjostrov.ru/catalogue/detail/reshetka_dlya_barbekyu_obemnaya_sledopyt_royal_40_kh30_kh_7_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/reshetka_gril_obemnaya_supermax_41_kh_37_kh_59_sm_stal/`
- `https://www.zelenyjostrov.ru/catalogue/detail/reshetka_gril_forester_mobile_so_syemnoy_ruchkoy_universalnaya_24_kh_30_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/polka_reshetka_dlya_vannoy_kleber_lite_nastennaya_na_silikonovom_kreplenii/`
- `https://www.zelenyjostrov.ru/catalogue/detail/reshetka_dlya_aerogrilya_s_shampurami_20_kh_13_kh_6_5_sm_metall/`

## Итоговые результаты по 10 парам

| № | SKU × магазин | Решение | Результат / ограничение |
|---:|---|---|---|
| 1 | `18878938 × Технодром` | Отклонить | Ранее открытый Amigo Ø26 мм для подвязки растений; не совпадает с зажимом для дуг 10–12 мм. URL не переоткрывался. |
| 2 | `35785953 × DNS` | Отклонить | Две новые страницы (Philips Avent SCH550/20 и Balio RT-18) предназначены для детского купания, обе показывают «Продажи прекращены». |
| 3 | `35785953 × Зелёный остров` | Проверить в браузере | Наводка Bestway 58072; прямой fetch карточки завершился ошибкой. Плавучесть, цена и наличие не подтверждены. |
| 4 | `35785953 × Палитра` | Проверить в браузере | Новая карточка не найдена; исторический URL ТБВ-2Б не открывался. |
| 5 | `35785953 × Технодром` | Проверить в браузере | Новая карточка не найдена; историческая ссылка на компас-свисток не открывалась. |
| 6 | `35785981 × Зелёный остров` | Проверить в браузере | Нового прямого бассейнового картриджа 10,6×20,3 см не найдено. |
| 7 | `35785981 × Палитра` | Проверить в браузере | Нового прямого бассейнового картриджа нужного размера не найдено. |
| 8 | `35785981 × Технодром` | Проверить в браузере | Нового прямого бассейнового картриджа нужного размера не найдено. |
| 9 | `80062402 × DNS` | Отклонить | ROYALGRILL BBQ time 45×25 см отличается по размеру и снята с продажи. |
| 10 | `80062402 × Зелёный остров` | Отклонить | Проверены 5 новых прямых решёток; все с другими габаритами/исполнением. Подробности — в итоговом отчёте. |

### Итог данных и проверки

- На уровне пар: **0 подтверждений, 4 отклонения, 6 пар на проверку в браузере**.
- Добавлены 10 строк кандидат×пара и 10 observations: 9 с вердиктом «Отклонить», 1 — «Проверить в браузере» (Bestway, fetch error). По парам без новой кандидатной карточки отрицательные observations не добавлялись.
- Создан `results/cycle_91_results.csv` в UTF-8 BOM с 18 исходными полями задания. Создан подробный отчёт `results/cycle_91_pool_thermometers_cartridge_grill_report.md`.
- `python3 tools/rebuild_all.py` завершился успешно: `live_search_candidates.csv` — 86 строк, `combined_results.csv` — 282, `manual_observations.json` — 112, `queue_coverage.csv` — 4 671.
- `python3 -m unittest discover -s tests -q`: **12/12 тестов пройдены**.

ARENA_CYCLE_DONE
