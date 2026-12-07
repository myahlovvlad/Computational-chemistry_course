# M03-L02 — публикационный пакет Stepik
Автором утверждены архитектура (36 основных + 8 дополнительных шагов) и T01–T09. Готовы 36 основных и 8 дополнительных исходных шагов. Офлайн-пакет технически принят (14/14 групп); ручная карта Stepik подготовлена и проверена. Фактическая публикация на Stepik и пилот ещё не проведены.
## Публикация T01
1. Создать текстовый/открытый шаг из core/01-T01-S01.md, подсказки предоставить последовательно; рубрика хранится отдельно.
2. Создать текстовый шаг из core/02-T01-S02.md. Схемы в тексте имеют текстовые эквиваленты. Не требуется внешнее изображение.
3. Создать тест с одним правильным вариантом из core/03-T01-S03.md и manifest.json. Настроить ключ и обратную связь из преподавательского пакета, повторную попытку и перемешивание вариантов. Не публиковать ключ до ответа.
Интерактивные и практические задания последующих блоков адаптируются к поддерживаемым типам Stepik; фактическая загрузка в Stepik не выполнялась.
Исходники: theory/modules/M03/lessons/L02/ и practicuum/modules/M03/lessons/L02/. Преподавательский пакет: publication/instructor/M03-L02/. Исходные практикумы A/B, статья и исходная рубрика сохраняются без изменений.

## Публикация T02
Шаги 4–7: теория, интерактивный текстовый шаг со ссылкой на V01.html, тест с одним правильным ответом, открытое задание. Тренажёр — автономный HTML с вшитыми RDKit-структурами; скачать файл и открыть браузером. Для Stepik разместить на HTTPS или приложить как файл, не ссылаться на GitHub blob как на выполняемую страницу. Реальный URL размещения пока не проверен.
Для воспроизводимости из корня репозитория: `python publication/instructor/M03-L02/generate_v01.py --check` (RDKit 2025.09.4) и `python publication/instructor/M03-L02/test_package.py`. Без --check генератор обновляет встроенные данные. Ключи хранить отдельно.

## Публикация T03
Шаги 8–11: теория, код RDKit с объяснениями, текстовый шаг с автономным V02.html, численный шаг. Для V02 предоставить HTML-файл или проверенный HTTPS-хостинг; браузерная модель не вызывает RDKit. Для проверки из корня: `python publication/instructor/M03-L02/test_t03_rdkit.py` и `python publication/instructor/M03-L02/test_package.py`. Ключ численного задания, критерии и ответы журнала — в instructor, не в условии задания. Журнал проверяется локально, не отправляет оценку в Stepik.

## Публикация T04
Шаги 12–15: теория, эксперимент GetMolFrags, текстовый шаг с V03.html, численный шаг. V03 содержит изображения и расчётные характеристики RDKit из исходной базы, исполняется без сети. Журнал и удаление компонента в копии — локальные упражнения. Предоставить HTML как файл или проверенную HTTPS-ссылку. Воспроизводимость: `python publication/instructor/M03-L02/generate_v03.py --check` (RDKit 2025.09.4), `python publication/instructor/M03-L02/test_t04_rdkit.py`, `python publication/instructor/M03-L02/test_package.py`. 

## Публикация T05
Шаги 16–19: теория, вычислительный эксперимент с V04, тест, открытое задание. V04 автономен, экспортирует локальный JSON протокола; не передаёт результаты в Stepik. Предоставить HTML-файл или проверенную HTTPS-ссылку. Из корня репозитория: `python publication/instructor/M03-L02/generate_v04.py --check`, `python publication/instructor/M03-L02/test_t05_rdkit.py`, `python publication/instructor/M03-L02/test_package.py`. Для генерации используется RDKit 2025.09.4. Эталон самостоятельного задания размещён отдельно.

## Публикация T06
Шаги 20–22: теория с RDKit, численный шаг (ключ отдельно), интеграционная карта T06-form-map.html. HTML предоставляется файлом или проверенной HTTPS-ссылкой. V05 зарезервирован для T08. Проверка: `python publication/instructor/M03-L02/generate_t06.py --check`, `python publication/instructor/M03-L02/test_t06_rdkit.py`, `python publication/instructor/M03-L02/test_package.py`. Версия RDKit 2025.09.4.

## Публикация T07
Шаги 23–26: дизайн, управляемый Notebook, протокол, открытое заключение. Раздать Notebook и журнал; запустить из клона курса. JSON Schema — ученический контракт, эталон — в instructor. Проверка из корня: `python publication/instructor/M03-L02/test_t07.py` (RDKit 2025.09.4, nbformat, nbclient, ipykernel, IPython, jsonschema), `python publication/instructor/M03-L02/test_package.py`. Тест выполняет Notebook и эталон в изолированных каталогах; оригинальные case и rubric сохранены.

## Публикация T08
Шаги 27–32: самостоятельный протокол, Notebook, аудит, карта, V05, досье. Ученический Notebook без решений; schema и t08_submit.py размещены в assets. Эталон и рубрика отдельно. Из корня: `python publication/instructor/M03-L02/test_t08.py` (RDKit 2025.09.4, jsonschema, nbformat), `python publication/instructor/M03-L02/test_package.py`. Служебная приёмка не присваивает научный PASS. Для новой версии результатов используйте отдельный COURSE_WORK_DIR; существующие отличающиеся файлы не перезаписываются.

## T09 и дополнительная траектория
Шаги 33–36: статья, извлечение, мини-рецензия, рефлексия. Из корня: `python publication/stepik/M03-L02/assets/extract_statin_table.py --check`, `python publication/instructor/M03-L02/test_t09.py`, `python publication/instructor/M03-L02/test_extended.py`, `python publication/instructor/M03-L02/test_package.py`. Требуются jsonschema, nbformat, RDKit 2025.09.4. E01–E08 — 45 минут дополнительно, после указанных в manifest блоков. COMPLETE_SOURCE_PENDING_FINAL_AUDIT не означает опубликованный урок. Проверить хостинг HTML и раздачу файлов, ключи отдельно.

## Итоговый пакет
См. TRAJECTORIES.md, DEPENDENCIES.md, SOURCE-LEDGER.md, PUBLISHING.md, platform-map.json. Сборка: python parser/build_m03_l02_manual.py --out tmp/m03-l02-release. Статус live NOT_RUN; exact CI отдельно. 36+8 без изменения архитектуры.


## Итоговая техническая приёмка, 07.12.2026

Статус: PASS, 14/14 групп проверки точных файлов коммита `1ee46399a8204b8d86d787d64a5e228dd56f2c8e`. [GitHub Actions](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/47818549382). Полный машинный отчёт: `publication/instructor/M03-L02/technical-acceptance.json`. 44 шага, 4 платформенных урока, 16 конфигураций оценивания; 25 блоков Python прошли синтаксический контроль, 7 HTML/JS — проверку и реальные Chromium E2E. Проверены пять SHA-256 PubChem, извлечение первичного XML, unittest, Notebook и передача досье. Первый запуск остановился на несовместимости Playwright и Ubuntu 26.04; исправлено закреплением Ubuntu 24.04. [Ученический архив](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/47818549382/artifacts/16058577806), [преподавательский архив](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/47818549382/artifacts/16058872502), [журналы и хеши](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/47818549382/artifacts/16058849085).

Архивы собраны из проверенного коммита, последующий коммит фиксирует только документацию и метаданные приёмки. Статус технической готовности не означает публикацию на Stepik: live-проверка, независимая рецензия, пилот, многобраузерная проверка NOT_RUN. Общекурсовой CI на проверенной ревизии на момент фиксации ещё выполнялся. Для досье проверять `technical_complete=true`, а не только текстовый статус. Существенные педагогические предложения P02/P03/P06 требуют отдельного авторского решения согласно LES; 44 шага и утверждённая архитектура сохранены.
