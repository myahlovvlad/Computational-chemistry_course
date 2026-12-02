# Формирование исследовательского пакета

Продолжите разобранный пример A после T07: истрадефиллин, CID 5311037. Используйте фактически созданные OUT и receipt.

~~~text
research_package/
  README.md
  data/compounds.json
  code/reproduce.py
  code/verify.py
  environment/environment.json
  environment/uv.lock
  metadata/input_manifest.json
  metadata/path_map.json
  results/result.json
  evidence/<версия>.json
  acceptance.json
  package_manifest.json
~~~

Создаём отдельную копию, не изменяем досье. В T07 уже определены ROOT, work, OUT, path, manifest_path, environment_path, lock_path, result_path и receipt.

~~~python
import shutil
PACKAGE = Path(tempfile.mkdtemp(prefix="T08_", dir=work))
folders = ["data", "code", "environment", "metadata", "results", "evidence"]
for folder in folders:
    (PACKAGE / folder).mkdir()
shutil.copyfile(path, PACKAGE / "data/compounds.json")
shutil.copyfile(manifest_path, PACKAGE / "metadata/input_manifest.json")
shutil.copyfile(environment_path, PACKAGE / "environment/environment.json")
shutil.copyfile(lock_path, PACKAGE / "environment/uv.lock")
shutil.copyfile(result_path, PACKAGE / "results/result.json")
shutil.copyfile(receipt, PACKAGE / "evidence" / receipt.name)
~~~

shutil.copyfile копирует байты, mkdir создаёт каталоги, mkdtemp выделяет уникальную папку. Для рабочего маршрута ниже используйте новый пакет, создаваемый готовым скриптом, а не незавершённую демонстрационную папку.

Исторический паспорт не изменяем; карта путей связывает practicuum/shared/data/compounds.json и data/compounds.json.

## Самостоятельный скрипт

Файл handoff/reproduce.py (в публикационном каталоге) содержит код:
~~~python
from pathlib import Path
import hashlib
import json
import argparse

def reproduce(root, cid):
    path = root / "data/compounds.json"
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    records = json.loads(raw.decode("utf-8"))
    selected = [record for record in records if record["cid"] == cid]
    if len(selected) != 1:
        raise ValueError("Ожидалась одна запись")
    spaced = raw + b" "
    result = {
        "kind": "calculated",
        "input_sha256": digest,
        "selected_cid": selected[0]["cid"],
        "same_bytes_after_whitespace_change": raw == spaced,
        "same_sha256_after_whitespace_change": hashlib.sha256(spaced).hexdigest() == digest,
        "semantic_identity": json.loads(spaced.decode("utf-8")) == records,
        "source_unchanged": path.read_bytes() == raw,
        "chemical_identity": "NOT_ESTABLISHED_BY_FILE_HASH"
    }
    passed = (not result["same_bytes_after_whitespace_change"]
              and not result["same_sha256_after_whitespace_change"]
              and result["semantic_identity"] and result["source_unchanged"])
    result["control_status"] = "PASS" if passed else "FAIL"
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Контрольный опыт T08")
    parser.add_argument("--cid", type=int, default=5311037)
    args = parser.parse_args()
    ROOT = Path(__file__).resolve().parents[1]
    print(json.dumps(reproduce(ROOT, args.cid), ensure_ascii=False, indent=2, allow_nan=False))
~~~
__file__ — путь скрипта; parents[1] — корень пакета; списковое включение отбирает записи. argparse читает аргументы командной строки; type=int требует целое число, default задаёт CID примера A. Скрипт использует стандартную библиотеку, не состояние Notebook, не меняет исходник. print выводит результат JSON. Для B передайте CID выбранной формы.

## README и полный маршрут

Шаблон:
### Воспроизводимый исследовательский пакет

Цель: проверить влияние конечного пробела на байтовое представление, SHA-256 и равенство разобранных объектов Python. Химический объект и CID указаны в metadata/input_manifest.json и acceptance.json. Исторический путь паспорта относится к репозиторию курса; metadata/path_map.json связывает его с data/compounds.json.

Требования: Python 3.12, стандартная библиотека. environment/environment.json и uv.lock описывают исходную среду T07; это не автоматическое восстановление всего окружения. Для повторения данного контрольного скрипта сторонние пакеты не нужны.

Изучите исходный код и получите SHA-256 реестра от автора через доверенный канал. Не запускайте непроверенный код. Из корня пакета выполните:

~~~bash
python code/verify.py
~~~

Проверьте package_integrity. Если PASS, после проверки кода выполните (на Linux может потребоваться python3.12):

~~~bash
python code/verify.py --run
~~~

Сохраните вывод за пределами исходного пакета. Для отдельного запуска reproduce.py передайте --cid с числом из acceptance.json (по умолчанию 5311037 для примера A). Не перезаписывайте результаты автора. Сравнение включает критерии и результат автора; независимую научную экспертизу не имитирует.

Контроль не устанавливает химическую идентичность или достоверность PubChem. Равенство объектов относится к конкретному разбору JSON. Самостоятельный контроль автора не равнозначен независимой проверке другим специалистом.


Для создания полного пакета (включая карты путей, скрипты, критерии и реестр) из T07 воспользуйтесь готовым скриптом курса. В Jupyter после T07:
~~~python
sys.path.insert(0, str(ROOT / "scripts"))
from build_m02_handoff import build
PACKAGE = build(OUT, receipt, work)
print(PACKAGE)
~~~
build проверяет связь паспорта, результата и свидетельства; копирует файлы, создаёт критерии и реестр в новом каталоге. При ошибке не подменяйте входы: проверьте, что выбраны документы одного запуска. Для общего исследования отдельно сохраните фактически использованный Notebook, его зависимости и версию; данный пакет воспроизводит только контрольный опыт. Проверьте права на передачу данных и исключите личные сведения из копии для распространения; редактирование оформляйте как новый пакет с новым реестром.
