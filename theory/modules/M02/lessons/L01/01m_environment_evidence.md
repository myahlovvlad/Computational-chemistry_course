# Паспорт среды и вычислительное свидетельство

Продолжайте в той же сессии после T07-D01.

~~~python
import sys
import platform
from importlib.metadata import version
print(sys.version)
print(sys.executable)
print(platform.platform())
print(platform.machine())
print(version("nbformat"))
print(version("matplotlib"))
~~~

sys.version — версия и сборка Python; sys.executable — путь интерпретатора; platform.platform() — описание платформы; platform.machine() — архитектура; version() читает метаданные установленного дистрибутива. При PackageNotFoundError проверьте окружение по T04. Версия не заменяет испытание работоспособности.

~~~python
lock_path = ROOT / "scripts/environment/uv.lock"
lock_raw = lock_path.read_bytes()
lock_hash = hashlib.sha256(lock_raw).hexdigest()
print(lock_hash)
from datetime import datetime, timezone
environment = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "python": sys.version,
    "executable": sys.executable,
    "platform": platform.platform(),
    "machine": platform.machine(),
    "packages": {
        "nbformat": version("nbformat"),
        "matplotlib": version("matplotlib")
    },
    "uv_lock_sha256": lock_hash
}
environment_path = OUT / "environment.json"
environment_path.write_text(
    json.dumps(environment, ensure_ascii=False, indent=2),
    encoding="utf-8")
~~~

read_bytes и sha256 фиксируют lock-файл, но не фактически установленные зависимости. datetime.now(timezone.utc) получает время UTC, isoformat() переводит его в текст; packages — вложенный словарь. Не копируйте версии из инструкции.

## Контролируемый эксперимент в памяти

~~~python
spaced = raw + b" "
same_bytes = raw == spaced
same_hash = hashlib.sha256(spaced).hexdigest() == digest
same_object = json.loads(spaced.decode("utf-8")) == records
source_unchanged = path.read_bytes() == raw
result = {
    "kind": "calculated",
    "input_sha256": digest,
    "selected_cid": card["cid"],
    "same_bytes_after_whitespace_change": same_bytes,
    "same_sha256_after_whitespace_change": same_hash,
    "semantic_identity": same_object,
    "source_unchanged": source_unchanged,
    "chemical_identity": "NOT_ESTABLISHED_BY_FILE_HASH"
}
passed = (not same_bytes and not same_hash
          and same_object and source_unchanged)
result["control_status"] = "PASS" if passed else "FAIL"
print(result["control_status"])
result_path = OUT / "result.json"
result_path.write_text(json.dumps(result, ensure_ascii=False,
                                  indent=2, allow_nan=False),
                       encoding="utf-8")
~~~

Ожидаемые значения по порядку: False, False, True, True. raw + b" " добавляет байт пробела; исходник не записывается. Здесь semantic_identity означает только равенство разобранных объектов Python. not инвертирует, and требует все условия; условное выражение выбирает статус; allow_nan=False запрещает нестандартные NaN и бесконечности в JSON. Статус получайте из фактического опыта, не подставляйте ожидаемый.

## Добавление свидетельства в существующее досье

~~~python
sys.path.insert(0, str(ROOT / "practicuum/shared"))
from course_support import init_dossier
from dossier_records import append_record
DOSSIER = init_dossier(work)
receipt = append_record(
    DOSSIER, "M02-L01", "A", result, ROOT,
    inputs=["practicuum/shared/data/compounds.json"],
    method="SHA-256 and parsed JSON comparison",
    conditions={
        "input_manifest": manifest_path.relative_to(ROOT).as_posix(),
        "environment": environment_path.relative_to(ROOT).as_posix(),
        "result": result_path.relative_to(ROOT).as_posix()
    },
    uncertainty="Chemical identity not established by file hash",
    decision="Review control status before proceeding")
print(receipt)
~~~

sys.path — пути поиска модулей; insert(0, ...) добавляет путь в начало; str преобразует путь в строку. init_dossier создаёт отсутствующие разделы, append_record добавляет отдельное свидетельство. M02-L01 — урок, A — пример, inputs — входы, method — метод, conditions — ссылки на паспорта, uncertainty — ограничение, decision — дальнейшее решение. scientific_review остаётся NOT_RUN. Механизм не является электронной подписью и не хеширует произвольный авторский Notebook автоматически: сохраните его версию отдельно.

Ожидаемая структура: my_research/T07_.../{input_manifest.json,environment.json,result.json}; my_research/evidence/M02-L01/...-A-....json; разделы досье, включая 01_question_and_sources.md и concept_map.json.

## Сравнение паспортов

| Параметр | Критерий |
|---|---|
| SHA-256 закреплённого входа, CID, определение величины, отбор | Совпадение |
| Алгоритм | Утверждённая версия |
| Версии библиотек | Установленные требования |
| ОС | Различие допустимо при подтверждённой совместимости |
| Абсолютный путь, дата | Могут различаться |
| Численный результат | Заранее обоснованный допуск |

Универсального численного допуска нет. Учебный сценарий: Windows и Linux, одинаковые данные, отбор и версии, MAE 0,698 в обоих случаях. Абсолютное расхождение 0; относительное 0%. Это симуляция, не новое межплатформенное испытание. Сравните с вариантами отсутствующих версий или изменённого отбора в тренажёре.
