# Цикл 90 — контрольная точка (в работе)

**Дата:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`
**Статус:** цикл завершён. Проверены все 10 выбранных пар; итоги — 0 «Подтвердить», 4 «Отклонить», 6 «Проверить в браузере». Пересборка и 12 тестов пройдены. Итоговый отчёт: [cycle_90_succinic_marble_gloves_clips_report.md](cycle_90_succinic_marble_gloves_clips_report.md).

## Правила и выборка

Продолжение открытого задания из `google_drive/LEMANA_ARENA_HANDOFF_2026-11-28.zip` (`00_ЗАДАНИЕ_АРЕНЕ_И_НАШИ_ПРАВИЛА.txt`): поиск новых прямых карточек только у DNS, Технодрома, Зелёного острова и Палитры. Поисковые индексы и архивные карты — для идентификации/поиска, не для подтверждения текущей цены/наличия. Ozon/WB — справка, Яндекс Маркет исключён. Не переоткрывать исторические URL для той же пары; не писать отрицательные observations для пар без строк-кандидатов; `combined_results.csv` напрямую не править.

`python3 tools/next_reserve_batch.py --limit 10 --json` выбрал 10 самых новых доступных пар. Перед циклом у каждой пары было 0 строк `live_search_candidates.csv` и `combined_results.csv`, 0 связанных observations. Число в столбце «исторических URL» — старые ссылки конкурентов, исключённые из повторного открытия.

| № | SKU × магазин | Товар из очереди | Исторических URL |
|---:|---|---|---:|
| 1 | `18876908 × DNS` | Янтарная кислота, 4 г | 0 |
| 2 | `18876908 × Технодром` | Янтарная кислота, 4 г | 0 |
| 3 | `18876991 × DNS` | Крошка мраморная декоративная «Белый лёд», 10 кг | 2 |
| 4 | `18876991 × Зелёный остров` | То же | 8 |
| 5 | `18876991 × Палитра` | То же | 5 |
| 6 | `18876991 × Технодром` | То же | 8 |
| 7 | `18878891 × DNS` | Перчатки специальные садовые, с когтями | 0 |
| 8 | `18878938 × DNS` | Зажим садовый, 10–12 мм | 0 |
| 9 | `18878938 × Зелёный остров` | То же | 0 |
| 10 | `18878938 × Палитра` | То же | 5 |

## Источники и промежуточная идентификация

- Сверены `01_ОЧЕРЕДЬ_ОТКРЫТЫХ_ПАР.csv`, `02_ИСТОРИЯ_КАНДИДАТОВ.csv`, свежий lookup `google_drive/LEMANA_ARENA_SOURCE_LOOKUP_FRESH_2026-11-28.csv`, локальные CSV/SQLite-карты магазинов в `google_drive/САД.zip`. Срезы магазинов используются только как leads.
- `18876908`: официальный индекс Лемана связывает SKU с янтарной кислотой 4 г; видимые характеристики индекса — порошок/стимулятор корнеобразования, состав янтарная кислота 98%, масса 0,004 кг. Прямой fetch страницы Лемана не удался; индекс использован только для идентификации исходника.
- `18876991`: официальный региональный индекс по SKU называет товар «Крошка мраморная декоративная “Белый лёд”, 10 кг»; индекс указывает BioMaster и российское происхождение. Прямая карточка Лемана не загрузилась; не использовать региональные цену/наличие как конкурентные данные.
- `18878891`: официальный индекс идентифицирует «Перчатки специальные садовые, с когтями»; описание указывает садовое рыхление/сбор мусора, резиновую основу и жёсткие пластиковые когти. Прямая карточка не загрузилась.
- `18878938`: официальная индексация подтверждает «Зажим садовый 10–12 мм»; назначение в индексированном описании — крепление парникового покрытия к дугам, пригодность для трубок Ø10–12 мм. Прямой fetch Лемана не удался.
- В свежем lookup (выгрузка 28.11.2026) точные строки есть для SKU `18876908`, `18878891`, `18878938`; у `18876991` свежая таблица строки не содержит.

## Проверенные новые прямые URL и поисковые наводки

- `18876908 × Технодром`: прямая карточка [янтарной кислоты JOY 10 г](https://www.tehnodrom.ru/catalog/detail/yantarnaya_kislota_joy_10_g/) показала 55 ₽ и наличие в 1 магазине; бренд JOY, код T2164819. Фасовка 10 г против исходных 4 г; в итоговом отчёте пара отклонена.
- `18876991 × Технодром`: прямая карточка [мраморной крошки «Рецепты Дедушки Никиты», белой, 5–10 мм, 1 кг](https://www.tehnodrom.ru/catalog/detail/kroshka_mramornaya_retsepty_dedushki_nikity_otbornaya_fr_5_10_mm_1_kg_belaya_/) показала 259 ₽ и наличие в 1 магазине; код T2338425. Иной бренд и фасовка против исходника BioMaster, 10 кг; пара отклонена.
- `18876991 × Зелёный остров`: наводка [крошка мраморная 3–5 мм, белая, 800 г](https://www.zelenyjostrov.ru/catalogue/detail/kroshka_mramornaya_3_5_mm_800_g_belaya/) найдена поиском, но прямой fetch не удался. Не считать текущей ценой/наличием; пара оставлена на проверку в браузере.
- `18878891 × DNS`: прямая [карточка перчаток GARDENA 202-20](https://www.dns-shop.ru/product/30a9ba21784f3330/percatki-gardena-202-20-material-trikotaz-komplekt-1-para/) показала «Продажи прекращены»; обычные трикотажные перчатки без когтей, не соответствуют исходнику; пара отклонена.
- `18878938 × Зелёный остров`: открыты новые прямые страницы [клипс «Стрекоза», 10 шт.](https://www.zelenyjostrov.ru/catalogue/detail/nabor_klips_dlya_rasteniy_strekoza_3_5_kh_3_5_sm_10_sht_v_assortimente/) (165 ₽) и [самоклеящихся креплений «Улитка», d 10 мм, 10 шт.](https://www.zelenyjostrov.ru/catalogue/detail/nabor_samokleyushchikhsya_krepleniy_dlya_vyushchikhsya_rasteniy_ulitka_greengo_d_10_mm_10_sht/) (112 ₽, старая цена 149 ₽). Это клипсы/крепления для стеблей и вьющихся растений, не зажимы для парникового покрытия; пара отклонена.
- `18878938 × Палитра`: новая поисковая наводка [«Зажим для парника D20 мм, 10 шт.»](https://palitra-vl.ru/?mark=00-00117796-zazhim-dlya-parnika-d20-mm-10sht-1-100); прямой fetch не удался. Не считать актуальной ценой/наличием; пара оставлена на проверку в браузере.

## Запреты на повторы

Для `18876991 × DNS` не открывать повторно:
- `https://www.dns-shop.ru/product/562462a3f11ea003/stiralno-susilnaa-masina-aeg-lwr96944b-belyj/`
- `https://www.dns-shop.ru/product/66a91b0598ce651a/stiralno-susilnaa-masina-aeg-lwr96944be-belyj/`

Для `18876991 × Зелёный остров` не открывать повторно:
- `https://www.zelenyjostrov.ru/catalogue/detail/kroshka_mramornaya_retsepty_dedushki_nikity_otbornaya_fr_5_10_mm_1_kg_belaya_/`
- `https://www.zelenyjostrov.ru/catalogue/detail/girlyanda_led_rosa_na_katushke_100m_1000_led_teplyy_belyy_8_rezh_zelenyy_provod_220v/`
- `https://www.zelenyjostrov.ru/catalogue/detail/stakan_royal_kroshka_7_kh_10_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/girlyanda_led_rosa_10_m_100_lamp_raznotsvetnye_usb_5v/`
- `https://www.zelenyjostrov.ru/catalogue/detail/girlyanda_led_rosa_10_m_100_lamp_tyeplyy_belyy_svet_usb_5v/`
- `https://www.zelenyjostrov.ru/catalogue/detail/girlyanda_led_rosa_10_m_100_lamp_kholodnyy_belyy_svet_usb_5v/`
- `https://www.zelenyjostrov.ru/catalogue/detail/shar_elochnyy_belyy_barkhat_d_10_sm/`
- `https://www.zelenyjostrov.ru/catalogue/detail/girlyanda_led_rosa_na_bobine_100_m_1000_lamp_kholodnyy_belyy_svet_svetlo_zelyenyy_provod_220v/`

Для `18876991 × Палитра` не открывать повторно:
- `https://palitra-vl.ru/?mark=00-00126277-ershik-dlya-unitaza-napolnyy-kroshka-keramika-belyy`
- `https://palitra-vl.ru/?mark=00-00126039-moyka-mramornaya-ekom-43-43-belyy-bez-sifona`
- `https://palitra-vl.ru/?mark=00-00126022-moyka-mramornaya-ekom-435-belyy-bez-sifona`
- `https://palitra-vl.ru/?mark=00-00126033-moyka-mramornaya-ekom-52-43-belyy-bez-sifona`
- `https://palitra-vl.ru/?mark=00-00119452-moyka-mramornaya-granfest-smart-430-belyy-430-h-430mm-bez-sifona`

Для `18876991 × Технодром` не открывать повторно:
- `https://www.tehnodrom.ru/catalog/detail/girlyanda_led_nit_rosy_10_m_100led_teplyy_svet_8_rezh_3khaa/`
- `https://www.tehnodrom.ru/catalog/detail/girlyanda_led_rosa_na_katushke_100m_1000_led_teplyy_belyy_8_rezh_zelenyy_provod_220v/`
- `https://www.tehnodrom.ru/catalog/detail/panel_pvkh_samokleyashchayasya_fbrush_3d_mozaika_mramornaya_volna_25_kh_25_sm_4_sht_up/`
- `https://www.tehnodrom.ru/catalog/detail/zerkalo_defesto_s_led_podsvetkoy_19w_60x50_cm_ik_vyklyuchatel_neytralnyy_belyy_svet_/`
- `https://www.tehnodrom.ru/catalog/detail/zerkalo_defesto_s_led_podsvetkoy_19w_50x60_cm_ik_vyklyuchatel_neytralnyy_belyy_svet_/`
- `https://www.tehnodrom.ru/catalog/detail/zaklepki_4_0_kh_10_mm_ral_9003_signalno_belyy_50_sht_matrix/`
- `https://www.tehnodrom.ru/catalog/detail/zerkalo_defesto_s_led_podsvetkoy_17w_40x60_cm_sensornyy_vyklyuchatel_neytralnyy_belyy_svet/`
- `https://www.tehnodrom.ru/catalog/detail/zerkalo_defesto_s_led_podsvetkoy_19w_60x50_cm_sensornyy_vyklyuchatel_neytralnyy_belyy_svet/`

Для `18878938 × Палитра` не открывать повторно:
- `https://palitra-vl.ru/?mark=20008115-klemmnyy-zazhim-vintovoy-kzv-15a-4-10mm-12par`
- `https://palitra-vl.ru/?mark=20008114-klemmnyy-zazhim-vintovoy-kzv-10a-2-5-6mm-12par`
- `https://palitra-vl.ru/?mark=00-00117797-zazhim-dlya-parnika-d12-mm-20sht-1-100`
- `https://palitra-vl.ru/?mark=20012499-klemmnyy-zazhim-vintovoy-kzv-20a-4-12mm-12par`
- `https://palitra-vl.ru/?mark=20008112-klemmnyy-zazhim-vintovoy-kzv-3a-1-2-5mm-12par`

Для `18878938 × Технодром` не открывать повторно:
- `https://www.tehnodrom.ru/catalog/detail/zazhim_dlya_plyenki_k_dugam_parnika_12mm_20_sht_upak/`
- `https://www.tehnodrom.ru/catalog/detail/zazhim_dlya_plyenki_k_dugam_parnika_20mm_10_sht_upak/`
- `https://www.tehnodrom.ru/catalog/detail/soedinitelnyy_izoliruyushchiy_zazhim_siz_1_3_17mm2_seryy_10sht_upak_stekker/`
- `https://www.tehnodrom.ru/catalog/detail/soedinitelnyy_izoliruyushchiy_zazhim_siz_2_1_3_75mm2_siniy_10sht_upak_stekker/`
- `https://www.tehnodrom.ru/catalog/detail/soedinitelnyy_izoliruyushchiy_zazhim_siz_5_3_17mm2_krasnyy_10sht_upak_stekker/`

No competitor URLs existed historically for the other selected pairs.

## Отдельная наводка вне порции — не включать в результаты цикла 90

Во время широкого поиска вне выбранной десятки была открыта новая прямая карточка для пары `18878938 × Технодром`, которая не входит в этот цикл. **Она не является проверкой пары №8 `18878938 × DNS` и не должна переноситься на DNS.** Не добавлять её в `live_search_candidates.csv`, `manual_observations.json` или итог цикла. Не переоткрывать URL: [зажимы для подвязки растений Amigo, Ø26 мм, 10 шт.](https://www.tehnodrom.ru/catalog/detail/zazhimy_dlya_podvyazki_rasteniy_f26mm_10sht_upak/) — код T2241860, ABS, 139 ₽ за упаковку, наличие в 1 магазине; диаметр и назначение отличаются от исходного садового зажима для парниковых дуг Ø10–12 мм. Если эта пара войдёт в следующую штатную порцию, использовать только уже зафиксированную прямую проверку (с учётом истории), не повторять запрос.

## Завершение цикла

Все 10 пар обработаны; итоговые решения приведены в [отчёте цикла 90](cycle_90_succinic_marble_gloves_clips_report.md): 0 «Подтвердить», 4 «Отклонить», 6 «Проверить в браузере». Из-за отсутствия строк кандидатов по десятке отрицательные observations не добавлялись, новые строки вручную не вносились, `combined_results.csv` напрямую не редактировался. Выполнен `python3 tools/rebuild_all.py`; после него в `queue_coverage.csv` — 4 671 строка данных, `live_search_candidates.csv` — 76, `combined_results.csv` — 272, `manual_observations.json` — 102 observations. `python3 -m unittest discover -s tests -q` пройден: 12 тестов.
