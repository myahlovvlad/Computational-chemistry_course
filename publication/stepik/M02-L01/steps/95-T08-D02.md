# Протокол приёмки исследования

Критерии устанавливаем до повторного запуска. Для данного контроля ожидаются точные значения:
~~~python
acceptance = {
    "selected_cid": 5311037,
    "input_sha256": digest,
    "same_bytes_after_whitespace_change": False,
    "same_sha256_after_whitespace_change": False,
    "semantic_identity": True,
    "source_unchanged": True,
    "control_status": "PASS"
}
~~~
Это ожидаемые условия, не наблюдения получателя. Готовый build формирует acceptance.json для выбранного CID. Для демонстрации принципа реестра (в новом каталоге после подготовки всех файлов, исключая сам реестр):
~~~python
files = {}
for file in sorted(PACKAGE.rglob("*")):
    if file.is_file() and file.name != "package_manifest.json":
        relative = file.relative_to(PACKAGE).as_posix()
        raw = file.read_bytes()
        files[relative] = {"bytes": len(raw),
                           "sha256": hashlib.sha256(raw).hexdigest()}
package_manifest = {"schema_version": 1, "files": files}
~~~
rglob рекурсивно ищет, sorted упорядочивает, is_file проверяет файл, relative_to строит путь, len возвращает число байтов. Не перезаписывайте готовый реестр после изменения файла: создайте новую версию пакета. Хеш реестра передаётся по доверенному каналу; сам реестр не доказывает подлинность.

## Проверка комплектности и результата

~~~python
manifest = json.loads((PACKAGE / "package_manifest.json").read_text(encoding="utf-8"))
checks = []
for relative, expected in manifest["files"].items():
    file = (PACKAGE / relative).resolve()
    file.relative_to(PACKAGE.resolve())
    exists = file.is_file()
    valid = (exists and file.stat().st_size == expected["bytes"]
             and hashlib.sha256(file.read_bytes()).hexdigest() == expected["sha256"])
    checks.append({"file": relative, "valid": valid})
print(checks)
~~~
items получает ключи и значения; resolve и relative_to ограничивают путь; stat().st_size — размер; and прекращает проверку при первом ложном условии. Этот фрагмент проверяет перечисленное, но не полноту реестра. Готовый verify.py дополнительно проверяет обязательные файлы, лишние файлы и символические ссылки. После проверки доверенного отпечатка и просмотра кода, из корня пакета запустите python code/verify.py; при PASS и проверенном коде — python code/verify.py --run. Последняя команда запускает контроль в новом процессе и сравнивает фактические данные с критериями и результатом автора. Не запускайте неизвестный код лишь потому, что хеш совпал.

## Численные допуски

Для CID, логических значений и хешей — точное совпадение. Для непрерывных результатов абсолютное расхождение Δ=|x_repeat−x_ref|; PASS при Δ≤ε, где ε обоснован до запуска. Тренажёр MAE использует условные допуски 0,001, 0,003, 0,005, не реальные критерии ESOL. При 0,705 против 0,698 Δ=0,007.

~~~python
import math
passed = math.isclose(0.700, 0.698, rel_tol=0.0, abs_tol=0.003)
print(passed)
~~~
rel_tol — относительный допуск, abs_tol — абсолютный. Этот пример избегает пограничного двоичного округления. Для 0,699 и 0,698 при abs_tol=0,001 двоичное представление может дать результат, отличающийся от десятичной арифметики; если требуется строгое сравнение опубликованных десятичных чисел, рассмотрите Decimal из строк. Для реальных метрик сравнивают неокруглённые значения и заранее обоснованный допуск.
