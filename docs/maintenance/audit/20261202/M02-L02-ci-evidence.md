# M02-L02 — фактическая техническая приёмка ручного пакета

Проверенный commit: 0d61f0ae136ad2f96ff8e7203d088f2108bbf8cb. Workflow: [46891852877](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46891852877), job 143497776399, completed/success. Целевое ядро Python 3.12, Linux, окружения base и chem из проекта. Результаты извлечены из итогового workflow job log. Этот файл — последующая фиксация доказательств, не изменение проверенного кода.

| Проверка | Результат |
|---|---|
| Реестр, карта и ключи | PASS, 154 шага / 92 ключа / 17 уроков |
| Синтаксис fenced Python | 114 блоков PASS (compile, не исполнение всех фрагментов) |
| Синтаксис JS | 9 скриптов PASS (node --check, не браузер) |
| T04 | 15/15 PASS |
| T05 | 33/33 PASS |
| T06 | batch checks PASS |
| T07 | T07 export regression PASS |
| T09 | 200/200, six central points, source SHA256 PASS |
| Публикационный пакет | OFFLINE_MANUAL_RELEASE_CANDIDATE_BUILT |
| unittest | 2/2 PASS (test_archives, test_registry) |
| A Notebook | PASS (исходный разбор) |
| B Notebook | PASS (только пустой шаблон; работа студента NOT_RUN) |

Основная траектория 87 шагов / 9 уроков / 30 ключей; углубление 67 шагов / 8 уроков / 62 ключа. Оценки времени 465 и 270 мин — проектные, не измеренные.

Архивы, фактические SHA-256 из build-report:
- learner.zip: db11518c84451737c0da97de9f340647c51d3145b39aef4039e3598e8f79a640
- teacher.zip: 37b744f4d662a4a4b6ab7e1a17756f1bcca98b15b412070f2eed068e621ce504

Артефакты workflow: learner-release-candidate ID 15610390175, technical-evidence ID 15610385514. Teacher.zip создан сборщиком, не включён в загруженный ученический артефакт; повторно собрать локально с python parser/build_m02_l02_manual.py --out tmp/m02-l02-manual.

Сквозной отчёт: ../20261130-stepik/M02-L02-cross-audit.md. Открытые содержательные правки P01–P07 требуют авторского согласования. Браузерная проверка, полное семантическое независимое рецензирование, проверка опубликованного Stepik, студенческий пилот NOT_RUN. Нельзя присваивать G4/G5 без оставшихся проверок. Полный курс вне M02-L02 проверяется отдельным workflow, его результат не включён в данное свидетельство.
