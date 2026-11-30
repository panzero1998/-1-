# Цикл 99 — контрольная точка

**Дата проверки:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1` · **Выборка:** следующие ровно 10 пар резерва после цикла 98, получены командой `python3 tools/next_reserve_batch.py --limit 10 --json`.

На старте после цикла 98: `combined_results.csv` — 352 строки по 186 парам; `live_search_candidates.csv` — 156 строк; `manual_observations.json` — 182 наблюдения. Имена и исходные URL целей ниже приведены из `queue_coverage.csv`/резервной очереди, не из текущей проверки исходных страниц.

## Выбранные пары

| № | SKU | Магазин | Исходное название | Исторических URL для пары |
|---:|---|---|---|---:|
| 1 | `81976647` | DNS | КАШПО ДЮНА D340ММ H 630ММ 9/42Л СЕРЫЙ | 0 |
| 2 | `81976647` | Палитра | КАШПО ДЮНА D340ММ H 630ММ 9/42Л СЕРЫЙ | 0 |
| 3 | `81976647` | Технодром | КАШПО ДЮНА D340ММ H 630ММ 9/42Л СЕРЫЙ | 0 |
| 4 | `81976649` | DNS | КАШПО ДЮНА D460ММ H 450ММ 50Л КРЕМОВЫЙ | 0 |
| 5 | `81976649` | Технодром | КАШПО ДЮНА D460ММ H 450ММ 50Л КРЕМОВЫЙ | 0 |
| 6 | `81988516` | DNS | ТОНИК ДЛЯ ХВОЙНЫХ, 15 Г | 0 |
| 7 | `81988516` | Зелёный остров | ТОНИК ДЛЯ ХВОЙНЫХ, 15 Г | 5 |
| 8 | `81988516` | Палитра | ТОНИК ДЛЯ ХВОЙНЫХ, 15 Г | 5 |
| 9 | `81988516` | Технодром | ТОНИК ДЛЯ ХВОЙНЫХ, 15 Г | 8 |
| 10 | `81990796` | DNS | АВАРИЙНАЯ СЕТКА ОРАНЖЕВАЯ ВЫСОТА 1,2 М | 0 |

Для всех десяти целей исходная ссылка в очереди — `https://lemanapro.ru/product/m-{SKU}`.

## История URL только для точных пар SKU × магазин

Для пар с нулём исторических URL выше в цикле 99 ранее не зафиксировано ссылок. Три пары тоника имеют перечисленную ниже историю; эти адреса относятся к другим товарам и не повторялись.

### `81988516 × Зелёный остров` — 5 URL

- https://www.zelenyjostrov.ru/catalogue/detail/kronshteyn_le_grand_dlya_pvkh_15_sm/
- https://www.zelenyjostrov.ru/catalogue/detail/dozator_dlya_zhidkogo_myla_15_kh_6_sm_/
- https://www.zelenyjostrov.ru/catalogue/detail/yashchik_dlya_melochey_31_x_17_x_15_sm_pvkh_tsveta_miks/
- https://www.zelenyjostrov.ru/catalogue/detail/rolik_dlya_blinov_15_kh_12_sm/
- https://www.zelenyjostrov.ru/catalogue/detail/melnitsa_dlya_pertsa_15_kh_5_sm_derevo

### `81988516 × Палитра` — 5 URL

- https://palitra-vl.ru/?mark=00-00093072-otvertka-dlya-tochnyh-rabot-tx15-precision-kraftool
- https://palitra-vl.ru/?mark=00-00104108-dyubel-dlya-gipsokartona-driva-neylon-15h38mm-5-sht
- https://palitra-vl.ru/?mark=00-00105804-rezhuschiy-element-dlya-plitkoreza-15h6h1-5mm-dlya-87613-87628-1-250
- https://palitra-vl.ru/?mark=00-00128515-tablichka-dlya-bani-podkova-15h15-sm-derevyannaya
- https://palitra-vl.ru/?mark=00-00030714-schetchik-dlya-vody-valtec-vlf-15u-1-2-universalnyy-s-kmch

### `81988516 × Технодром` — 8 URL

- https://www.tehnodrom.ru/catalog/detail/kronshteyn_le_grand_dlya_pvkh_15_sm/
- https://www.tehnodrom.ru/catalog/detail/smesitel_dlya_kukhni_bz15_briz_breeze_khrom_voda/
- https://www.tehnodrom.ru/catalog/detail/dozator_dlya_zhidkogo_myla_15_kh_6_sm_/
- https://www.tehnodrom.ru/catalog/detail/nozhovka_dlya_gkl_150_mm_decor/
- https://www.tehnodrom.ru/catalog/detail/shlang_dlya_dusha_av0115s_1_5_m_nerzhaveyushchaya_stal_tsvet_khrom/
- https://www.tehnodrom.ru/catalog/detail/shlang_dlya_dusha_rain_antitvist_150_sm_pvkh_latun_grafit/
- https://www.tehnodrom.ru/catalog/detail/uplotnitel_dlya_okon_i_dverey_e_150_belyy_9_kh_4_mm_75_m_dvoynogo/
- https://www.tehnodrom.ru/catalog/detail/ruchka_morelli_dlya_razdvizhnykh_dverey_mhs150_sn_belyy_nikel/

## Проверка и результат

- Прямые страницы Лемана по SKU `81976647`, `81976649`, `81988516` и `81990796` завершились общей ошибкой извлечения. HTTP-код и конечный URL инструмент не сообщил; цены и наличие исходников неизвестны.
- Новые прямые карточки конкурентов: кашпо Дюна 19,5 л кремовое Технодрома (рассмотрено отдельно для двух SKU), удобрение Фаско 5М 1 кг Зелёного острова и субстрат ZION 700 г Технодрома. Все четыре строки `cycle_99_results.csv` привязаны к проверенным страницам и отклонены по зафиксированному несовпадению. Решения не переносятся на другие SKU или магазины.
- Карточка кашпо Технодрома ранее была использована для другой пары `81976646 × Технодром` в цикле 98. Для двух текущих пар её URL новый относительно их собственных историй и был повторно открыт; решения для SKU оценены отдельно.
- Архивная карточка Палитры на серое кашпо Дюна 5,5 л и архивная ссылка на удобрение «Богатырь» 50 г были только наводками: прямые страницы не извлеклись. Их цены, остатки и актуальность в результаты не переносились.
- По парам без новой пригодной прямой карточки отрицательные строки не создавались. Поиск не доказывает отсутствия товаров.

Подробные доказательства, текущие ограничения и итоги — в [отчёте цикла 99](cycle_99_report.md); четыре строки — в [CSV цикла](cycle_99_results.csv).
