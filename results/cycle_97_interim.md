# Цикл 97 — контрольная точка (завершено)

**Выборка:** следующие ровно 10 пар из `python3 tools/next_reserve_batch.py --limit 10 --json` после цикла 96 · **Дата:** 2026-11-28 · **Ветка:** `arena/c08bbca7-1`.

Базовый срез до цикла: `combined_results.csv` — 345 строк / 181 пара; `live_search_candidates.csv` — 149 строк; `manual_observations.json` — 175 наблюдений; `queue_coverage.csv` — 4671 пара. Названия целей взяты из очереди и свежей таблицы по точной паре SKU×магазин. Три прямые ссылки Лемана, открытые в этом цикле, завершились общей ошибкой извлечения; HTTP-код и конечный URL неизвестны, поэтому цена/наличие исходников и детали, которых нет в названии очереди, не считаются проверенными.

## Выбранные пары

| № | SKU | Магазин | Исходное название | Попыток в предшествующей истории |
|---:|---|---|---|---:|
| 1 | `81966315` | Палитра | ПОДДОНЫ ДЛЯ БАРБЕКЮ NATERIAL A 34Х22Х3 | 6 |
| 2 | `81966315` | Технодром | ПОДДОНЫ ДЛЯ БАРБЕКЮ NATERIAL A 34Х22Х3 | 5 |
| 3 | `81967233` | DNS | БАК ПИЩЕВОЙ ГРОССО 58Л С КРЫШКОЙ | 0 |
| 4 | `81967233` | Зелёный остров | БАК ПИЩЕВОЙ ГРОССО 58Л С КРЫШКОЙ | 0 |
| 5 | `81967233` | Палитра | БАК ПИЩЕВОЙ ГРОССО 58Л С КРЫШКОЙ | 0 |
| 6 | `81967233` | Технодром | БАК ПИЩЕВОЙ ГРОССО 58Л С КРЫШКОЙ | 0 |
| 7 | `81967238` | DNS | ФЛЯГА ГРАНДЕ 100Л БЕЛАЯ | 1 |
| 8 | `81967238` | Зелёный остров | ФЛЯГА ГРАНДЕ 100Л БЕЛАЯ | 7 |
| 9 | `81967238` | Палитра | ФЛЯГА ГРАНДЕ 100Л БЕЛАЯ | 3 |
| 10 | `81967238` | Технодром | ФЛЯГА ГРАНДЕ 100Л БЕЛАЯ | 8 |

Исторические URL ниже сверены по точной паре SKU×магазин; повторно не открывать.

## Исторические URL, не повторять на той же паре

### `81966315 × Палитра`
- https://palitra-vl.ru?mark=00-00011534
- https://palitra-vl.ru?mark=00-00027381
- https://palitra-vl.ru?mark=00-00090821
- https://palitra-vl.ru?mark=00-00109870
- https://palitra-vl.ru?mark=00-00124296
- https://palitra-vl.ru?mark=00-00125236

### `81966315 × Технодром`
- https://tehnodrom.ru/catalog/detail/chipsy_o_potao_kartofelnye_zapechennye_so_vkusom_barbekyu_62_gr
- https://tehnodrom.ru/catalog/detail/element_soedinitelnyy_dlya_karnizov_sm_3_sht_up
- https://tehnodrom.ru/catalog/detail/kovrik_antiprigarnyy_teflonovyy_dlya_barbekyu_i_vypechki_40_kh_30_sm_chernyy
- https://tehnodrom.ru/catalog/detail/nabor_aksessuarov_dlya_barbekyu_kistochka_shchetka_17_19_sm
- https://tehnodrom.ru/catalog/detail/nabor_priborov_dlya_barbekyu_3_pr_lopatka_shchiptsy_vilka_33_24_33_sm_derevyannaya_ruchka_nerzh_stal

### `81967238 × DNS`
- https://dns-shop.ru/product/f89e3d42476bd0a4

### `81967238 × Зелёный остров`
- https://zelenyjostrov.ru/catalogue/detail/bumaga_upakovochnaya_domik_70_x_100_sm_2_rulona_belaya
- https://zelenyjostrov.ru/catalogue/detail/bumaga_upakovochnaya_snezhinki_70_x_100_sm_2_rulona_belaya
- https://zelenyjostrov.ru/catalogue/detail/lenta_upakovochnaya_atlasnaya_10_mm_kh_1_m_belaya
- https://zelenyjostrov.ru/catalogue/detail/podstavka_dlya_kashpo_barri_100_sm_belaya
- https://zelenyjostrov.ru/catalogue/detail/shkura_60_kh_100_sm_iskusstvennaya_belaya
- https://zelenyjostrov.ru/catalogue/detail/shtora_rulonnaya_delfa_gloria_100_kh_170_sm_lira_belaya
- https://zelenyjostrov.ru/catalogue/detail/shtora_rulonnaya_delfa_lyen_2800_belaya_100_kh_160_sm

### `81967238 × Палитра`
- https://palitra-vl.ru?mark=00-00111373
- https://palitra-vl.ru?mark=00-00125100
- https://palitra-vl.ru?mark=f0030558

### `81967238 × Технодром`
- https://tehnodrom.ru/catalog/detail/adapter_s_khomutom_1_2_dlya_podklyucheniya_k_kranu_bez_rezby_amigo_grande
- https://tehnodrom.ru/catalog/detail/adapter_s_khomutom_3_4_dlya_podklyucheniya_k_kranu_bez_rezby_amigo_grande
- https://tehnodrom.ru/catalog/detail/nit_p_p_kruchenaya_belaya_100_m
- https://tehnodrom.ru/catalog/detail/obuvnitsa_praktik_home_go_60_belaya
- https://tehnodrom.ru/catalog/detail/polka_ldsp_praktik_home_gshw_90kh40_belaya
- https://tehnodrom.ru/catalog/detail/stoyka_praktik_home_gs_100_belaya
- https://tehnodrom.ru/catalog/detail/stoyka_praktik_home_gs_120_belaya
- https://tehnodrom.ru/catalog/detail/zaglushka_dlya_podokonnika_stella_belaya

Для всех четырёх пар SKU `81967233` предшествующая история кандидатов была пустой; у остальных шести пар перечислены исторические URL, которые не повторялись.

## URL и результаты текущего цикла

### Прямые карточки конкурентов, внесённые в данные

Пять новых URL Технодрома открылись; карточки, цена/наличие и причины отказа приведены в [CSV цикла 97](cycle_97_results.csv) и в итоговом [отчёте](cycle_97_report.md):

- `81966315 × Технодром`: https://www.tehnodrom.ru/catalog/detail/reshetka_gril_34_5_x_20_5_x_47_5_sm_stal/ — стальная решётка-гриль, не поддон.
- `81967233 × Технодром`: https://www.tehnodrom.ru/catalog/detail/yemkost_udaroprochnaya_dlya_sukhikh_smesey_50_l_ruchka_2k_decor/ — ёмкость для сухих строительных смесей, 50 л.
- `81967233 × Технодром`: https://www.tehnodrom.ru/catalog/detail/taz_stroitelnyy_kruglyy_plastmassovyy_60l/ — строительный таз 60 л, без крышки.
- `81967233 × Технодром`: https://www.tehnodrom.ru/catalog/detail/taz_stroitelnyy_pryamougolnyy_plastmassovyy_60l/ — строительный таз 60 л, без крышки.
- `81967238 × Технодром`: https://www.tehnodrom.ru/catalog/detail/taz_stroitelnyy_kruglyy_plastmassovyy_90l/ — строительный таз 90 л, без крышки.

Все пять отклонены по прямым расхождениям типа/назначения, конструкции и/или объёма; текущие цены и наличие относятся только к карточкам Технодрома. Решение по каждой паре вынесено отдельно.

### Карточки, не загрузившиеся напрямую

Попытки ниже завершились общей ошибкой `fetch_page`; HTTP-код и конечный URL инструмент не сообщил. Поисковые сниппеты, название URL и архивные цена/остаток не использованы как доказательство и не добавлены в JSON/CSV.

- `81966315 × Палитра`: https://palitra-vl.ru/?mark=00-00046954-reshetka-gril-300-h-400mm-hromirovannaya-camping-palisad
- `81967233 × Палитра`: кандидатная карточка пищевой бочки 65 л — https://palitra-vl.ru/?mark=f0020791 (проверялись также варианты с описательным slug и `www`); бак универсальный 60 л — https://palitra-vl.ru/?mark=00-00128614; бочка-бидон 60 л — https://palitra-vl.ru/?mark=f0018040
- `81967238 × Палитра`: бак пластмассовый «Геркулес» 100 л — https://palitra-vl.ru/?mark=00-00005415 (проверялся также вариант URL с описательным slug)

В поисковых сниппетах страницы [пищевой бочки Палитры 65 л](https://palitra-vl.ru/?mark=f0020791) встречались противоречивые статусы наличия: «нет в наличии/ожидается» и «есть в наличии (11)» [1](https://palitra-vl.ru/?mark=f0020791) [1](https://palitra-vl.ru/?mark=f0020791). Прямое извлечение страницы не удалось. Ни цену, ни остаток, ни соответствие этого лида цели не фиксировать как проверенные.

### Поиск без пригодной новой прямой карточки

Для `81967233 × DNS`, `81967233 × Зелёный остров`, `81967238 × DNS` и `81967238 × Зелёный остров` новые конкретные прямые страницы конкурентов, пригодные для проверки, не найдены. Выборочные запросы и архивные списки — только подсказки; отрицательные строки не создавались. Отсутствие найденной страницы не доказывает отсутствия товара.

## Целевые карточки Лемана

Проверены прямые URL из очереди, но извлечение каждого завершилось общей ошибкой, без известного HTTP-кода:
- https://lemanapro.ru/product/m-81966315
- https://lemanapro.ru/product/m-81967233
- https://lemanapro.ru/product/m-81967238

Поэтому для сопоставления использовались только названия целей из очереди/свежей таблицы. Цена и наличие исходников, а также дополнительные параметры, не вошедшие в исходное название, не подтверждены.

## Ограничения цикла

1. Ровно десять зарезервированных пар; решения не переносились между магазинами.
2. По каждой паре выполнялся отдельный поиск. В CSV/JSON записаны только новые конкретные карточки, открытые напрямую; для не загрузившихся страниц отрицательных строк нет.
3. Поисковые сниппеты, архивные данные, slug, редиректы и недоступные страницы не считались доказательством текущего предложения.
4. Все использованные прямые URL сверены с историей пары SKU×магазин; `combined_results.csv` пересобран скриптом и вручную не менялся.

## Завершение цикла 97

Пять новых прямых карточек по трём парам внесены и отклонены; совпадений и новых подтверждений нет. Для семи остальных пар пригодных новых прямых карточек не получено, поэтому отрицательные строки не создавались. Итог — [отчёт цикла](cycle_97_report.md) и [5 строк результата](cycle_97_results.csv).
