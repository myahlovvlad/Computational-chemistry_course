# Паспорт исходных данных

Продолжим разобранное исследование A (истрадефиллин). Выполняйте ячейки последовательно из корня курса в профиле base.

~~~python
from pathlib import Path
import tempfile
import hashlib
import json
ROOT = Path.cwd().resolve()
work = ROOT / "practicuum/workspace/my_research"
work.mkdir(parents=True, exist_ok=True)
OUT = Path(tempfile.mkdtemp(prefix="T07_", dir=work))
print(OUT)
~~~

Path.cwd() получает рабочий каталог, resolve() — абсолютный разрешённый путь; оператор / присоединяет компонент пути; mkdir создаёт каталоги (parents=True — родителей, exist_ok=True допускает существующий каталог); mkdtemp создаёт уникальную папку; print показывает её. hashlib вычисляет хеши, json разбирает и сохраняет JSON.

~~~python
path = ROOT / "practicuum/shared/data/compounds.json"
raw = path.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
records = json.loads(raw.decode("utf-8"))
selected = []
for record in records:
    if record["cid"] == 5311037:
        selected.append(record)
print(len(selected))
if len(selected) != 1:
    raise ValueError("Ожидалась одна запись")
card = selected[0]
~~~

read_bytes читает байты; sha256/hexdigest создают отпечаток; decode декодирует UTF-8; loads разбирает JSON. Цикл for перебирает записи, if проверяет CID, append добавляет совпадение, len подсчитывает их. != означает неравенство, raise прекращает блок при нарушении критерия. selected[0] извлекает единственный элемент только после проверки. Ожидается одно совпадение.

~~~python
input_manifest = {
    "path": path.relative_to(ROOT).as_posix(),
    "bytes": len(raw),
    "sha256": digest,
    "encoding": "utf-8",
    "record_count": len(records),
    "selected_record": {
        "name": card["name"],
        "cid": card["cid"],
        "source_url": card["source_url"],
        "source_sha256": card["source_sha256"],
        "property_kind": card["property_kind"]
    }
}
~~~

| Поле | Исследовательский вопрос |
|---|---|
| path | Какой файл? |
| bytes | Каков размер? |
| sha256 | Соответствует ли отпечатку? |
| encoding | Как декодировать? |
| record_count | Сколько записей? |
| selected_record | Какой объект? |
| source_url | Откуда сведения? |
| source_sha256 | Какой отпечаток источника сохранён? |
| property_kind | Каков характер сведений? |

relative_to(ROOT) делает путь относительным; as_posix() использует разделители /. sha256 вычислен для текущего файла; source_sha256 извлечён из метаданных, не проверен повторной загрузкой ответа PubChem.

~~~python
manifest_path = OUT / "input_manifest.json"
manifest_text = json.dumps(input_manifest, ensure_ascii=False, indent=2)
manifest_path.write_text(manifest_text, encoding="utf-8")
saved = json.loads(manifest_path.read_text(encoding="utf-8"))
print(saved == input_manifest)
~~~

dumps преобразует словарь в текст, ensure_ascii=False сохраняет Unicode, indent=2 задаёт отступы; write_text записывает, read_text читает, loads разбирает, == сравнивает структуры. Ожидается True. Это контроль сохранения, не достоверности всех полей.
