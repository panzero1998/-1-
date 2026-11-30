# Цикл 101 — контрольная точка

**Дата проверки:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1` · **Выборка:** следующие ровно 10 пар после цикла 100, выбраны `python3 tools/next_reserve_batch.py --limit 10 --json`.

На старте после цикла 100: `combined_results.csv` — 356 строк по 190 парам; `live_search_candidates.csv` — 160 строк; `manual_observations.json` — 186 наблюдений. Названия и исходные ссылки ниже сверены с резервной очередью и `queue_coverage.csv`.

## Выбранные пары

| № | SKU | Магазин | Исходное название | Попыток в истории |
|---:|---|---|---|---:|
| 1 | `82018522` | DNS | ПОКРЫТИЕ ДЛЯ БАССЕЙНА 4.7 М | 4 |
| 2 | `82018522` | Зелёный остров | ПОКРЫТИЕ ДЛЯ БАССЕЙНА 4.7 М | 6 |
| 3 | `82018522` | Палитра | ПОКРЫТИЕ ДЛЯ БАССЕЙНА 4.7 М | 8 |
| 4 | `82018522` | Технодром | ПОКРЫТИЕ ДЛЯ БАССЕЙНА 4.7 М | 8 |
| 5 | `82018524` | Зелёный остров | ТЕНТ Д/БАССЕЙНА BESTWAY 14/4,27М | 0 |
| 6 | `82018524` | Палитра | ТЕНТ Д/БАССЕЙНА BESTWAY 14/4,27М | 0 |
| 7 | `82018524` | Технодром | ТЕНТ Д/БАССЕЙНА BESTWAY 14/4,27М | 0 |
| 8 | `82027012` | DNS | ВКЛАДЫШ ПЭ В БОЧКУ 200Л (100МК,ПРЯМОЙ) | 0 |
| 9 | `82027012` | Технодром | ВКЛАДЫШ ПЭ В БОЧКУ 200Л (100МК,ПРЯМОЙ) | 8 |
| 10 | `82033278` | DNS | КЛЮЧ ДЛЯ ВОДЯНОЙ РОЗЕТКИ | 8 |

Для всех десяти пар исходная ссылка в очереди — `https://lemanapro.ru/product/m-{SKU}`.

## История URL только для выбранных пар SKU × магазин

Исторические URL ниже сверены с handoff и не повторялись. У пар с нулём попыток в handoff URL-истории нет.

### `82018522 × DNS` — 4 URL

- https://www.dns-shop.ru/product/569d78c97965d0a4/asik-modulnyj-dla-instrumenta-i-prinadleznostej-makita-makpac-4/
- https://www.dns-shop.ru/product/c26aab6571ae1f9f/instrument-dla-zadelki-kbt-pd-04/
- https://www.dns-shop.ru/product/eae8640515d9b4e9/instrument-dla-zacistki-kbt-ks-352/
- https://www.dns-shop.ru/product/b4a537edeb9e6e26/noz-dla-gazonokosilki-finepower-glb430/

### `82018522 × Зелёный остров` — 6 URL

- https://www.zelenyjostrov.ru/catalogue/detail/balzam_dlya_gub_nivea_bazovyy_ukhod_4_8_g/
- https://www.zelenyjostrov.ru/catalogue/detail/nabor_dlya_vodki_quadro_7_predmetov/
- https://www.zelenyjostrov.ru/catalogue/detail/balzam_dlya_gub_nivea_akva_zabota_4_8_g/
- https://www.zelenyjostrov.ru/catalogue/detail/marker_dlya_beloy_doski_nabor_iz_4_kh/
- https://www.zelenyjostrov.ru/catalogue/detail/kazan_satoshi_chugun_30_sm_4_4_l_antiprigarnoe_pokrytie/
- https://www.zelenyjostrov.ru/catalogue/detail/ochki_dlya_chteniya_c4_u_3_0_oprava_krasno_korichnevaya

### `82018522 × Палитра` — 8 URL

- https://palitra-vl.ru/?mark=00-00126434-termometr-dlya-basseyna-vodnyy-tbv-2b-1-10
- https://palitra-vl.ru/?mark=00-00092541-grunt-akrilatnyy-dlya-plit-osb-neomid-7kg
- https://palitra-vl.ru/?mark=00028539-kley-dlya-potolochnyh-plit-quality-4-0kg-1-4
- https://palitra-vl.ru/?mark=00026294-koush-dlya-stalnogo-trosa-4mm
- https://palitra-vl.ru/?mark=00-00070372-nakleyki-dlya-akciy-best-price-4-h-4-sm-11-m
- https://palitra-vl.ru/?mark=00-00012396-kley-dlya-napolnyh-pokrytiy-dali-7kg
- https://palitra-vl.ru/?mark=00-00075600-adapter-dlya-udarnyh-golovok-1-f---3-4-m-jonnesway-pod-zakaz
- https://palitra-vl.ru/?mark=00-00023655-adapter-rezbovoy-dlya-nivelirov-5-8-1-4

### `82018522 × Технодром` — 8 URL

- https://www.tehnodrom.ru/catalog/detail/prisoska_dlya_stekla_kauchuk_bestsvetnyy_4_sht/
- https://www.tehnodrom.ru/catalog/detail/shlang_slivnoy_dlya_stiralnoy_mashiny_4_m_v_pakete/
- https://www.tehnodrom.ru/catalog/detail/pokrytie_rezinovoe_gryazezashchitnoe_zigzag_90_sm_4_5_mm_seroe/
- https://www.tehnodrom.ru/catalog/detail/pokrytie_rezinovoe_gryazezashchitnoe_zigzag_90_sm_4_5_mm_chernoe/
- https://www.tehnodrom.ru/catalog/detail/kraska_dlya_betonnykh_polov_siblkz_seraya_4_kg/
- https://www.tehnodrom.ru/catalog/detail/yashchik_dlya_khraneniya_bergen_40l_naturalnyy/
- https://www.tehnodrom.ru/catalog/detail/pistolet_dlya_podkachki_shin_pnevmaticheskiy_matrix/
- https://www.tehnodrom.ru/catalog/detail/grunt_pitatelnyy_plodorodie_primorya_dlya_komnatnykh_rasteniy_5_l/

### `82027012 × Технодром` — 8 URL

- https://www.tehnodrom.ru/catalog/detail/podves_pryamoy_knauf_60_27_udlinennyy_200_mm/
- https://www.tehnodrom.ru/catalog/detail/soedinitel_pryamoy_ploskogo_kanala_s_kruglym_120_60_d100/
- https://www.tehnodrom.ru/catalog/detail/podves_pryamoy_60_kh_27_mm/
- https://www.tehnodrom.ru/catalog/detail/kryuchok_pryamoy_l_20_sm_chernyy_1/
- https://www.tehnodrom.ru/catalog/detail/kryuchok_pryamoy_l_20_sm_chernyy/
- https://www.tehnodrom.ru/catalog/detail/podves_pryamoy_knauf_60_27_120_mm/
- https://www.tehnodrom.ru/catalog/detail/kran_sharovoy_so_sgonom_pryamoy_vn_nar_1_2_babochka_aqualink/
- https://www.tehnodrom.ru/catalog/detail/ochki_zashchitnye_s_pryamoy_ventilyatsiey_stayer_standard_/

### `82033278 × DNS` — 8 URL

- https://www.dns-shop.ru/product/074b6ccfa5a12ff4/instrument-dla-zadelki-vention-kech0/
- https://www.dns-shop.ru/product/b87a379e785528b1/sredstvo-dla-myta-holodilnika-premium-house/
- https://www.dns-shop.ru/product/591b138bae0b8a5a/instrument-dla-zadelki-5bites-ly-t2020b/
- https://www.dns-shop.ru/product/272fe2a42d595b32/instrument-dla-zadelki-kbt-pd-01/
- https://www.dns-shop.ru/product/591b1399ae0b8a5a/instrument-dla-zadelki-5bites-ly-t3141/
- https://www.dns-shop.ru/product/3a2f344e8301c77c/instrument-dla-zadelki-lanmaster-twt-pnd-lsa-a/
- https://www.dns-shop.ru/product/5c5ce768745ff107/instrument-dla-zadelki-lanmaster-twt-pnd-lsa-b/
- https://www.dns-shop.ru/product/c26aab6571ae1f9f/instrument-dla-zadelki-kbt-pd-04/

### Пары без URL в истории

- `82018524 × Зелёный остров`
- `82018524 × Палитра`
- `82018524 × Технодром`
- `82027012 × DNS`

## Выполненные проверки и статус данных

- Запрошены прямые исходные страницы Лемана для SKU `82018522`, `82018524`, `82027012` и `82033278`. Все четыре обращения завершились общей ошибкой извлечения. Инструмент не сообщил HTTP-коды или конечные URL; цены и наличие исходников не установлены.
- По бассейновым покрытиям искали варианты названия и размера `4.7 м`, `4.27 м`/`14 ft`, Bestway и модель `58248` на страницах и в результатах целевых магазинов. По вкладышу проверяли формулировки про бочку 200 л, 100 мкм и прямое дно для DNS/Технодрома; по ключу — точное название и варианты с водяной розеткой/гидрантом. Сниппеты, архивные записи, страницы Лемана и других продавцов не считались предложениями проверяемых магазинов.
- В поисковой выдаче Зелёного острова появился общий полипропиленовый тент 3×4 м; прямой запрос его страницы завершился ошибкой. Цена, наличие и характеристики страницы не использовались; строки по нему нет.
- Для `82018522 × DNS` напрямую открыта новая карточка [тент-чехла Bestway 58241](https://www.dns-shop.ru/product/6c29b08fbdd82eb1/tent-cehol-bestway-58241/). Страница указывает диаметр бассейна 305 см и статус «Продажи прекращены»; это не активное предложение и не целевой размер 4,7 м. Карточка отклонена только для этой пары, без вывода об отсутствии подходящего покрытия у DNS. URL отсутствовал в истории этой пары.
- В [CSV цикла 101](cycle_101_results.csv) — одна строка по этой проверенной прямой карточке. Для остальных девяти пар нет подходящей новой прямой карточки и отрицательные записи не добавлялись; это ограничение текущего поиска, не утверждение об отсутствии товаров.

Подробный итог и основания решений — в [отчёте цикла 101](cycle_101_report.md).
