# Как проверить сохранность после записи?

Наличие файла не доказывает правильность содержания. Round-trip — прямое и обратное преобразование с проверкой результата. SHA-256 проверяет байты, а не научный смысл. Добавление пустой строки или перестановка ключей изменяет байты без изменения структурированных данных; замена числа bool, изменение концентрации и удаление отчёта меняют оба уровня.

```python
import matplotlib

restored_packet = json.loads(json_path.read_text(encoding="utf-8"))
assert canonical(restored_packet) == canonical(packet)
print("JSON round-trip: PASS")

with csv_path.open(encoding="utf-8", newline="") as stream:
    reader = csv.DictReader(stream)
    assert reader.fieldnames == fields
    restored_rows = list(reader)
assert restored_rows == csv_rows
for row in restored_rows:
    position = int(row["batch_pos"])
    original = original_inputs[position - 1]
    assert canonical(json.loads(row["input_json"])) == canonical(original)
print("CSV round-trip: PASS")

def file_sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

artifact_names = ["reports.json", "reports.csv", "concentrations.png", "concentrations.svg"]
artifacts = []
for name in artifact_names:
    path = OUT / name
    artifacts.append({"name": name, "size_bytes": path.stat().st_size,
                      "sha256": file_sha256(path)})

manifest = {
    "schema_version": 1, "lesson_id": "M02-L02", "run_id": OUT.name,
    "result_kind": "calculated", "python_version": sys.version.split()[0],
    "matplotlib_version": matplotlib.__version__,
    "input_count": len(original_inputs), "report_count": len(normalized_reports),
    "source_sha256": source_sha256, "input_snapshot_sha256": input_sha256,
    "artifacts": artifacts
}
manifest_path = OUT / "manifest.json"
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2,
                                    allow_nan=False), encoding="utf-8")
restored_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
assert canonical(restored_manifest) == canonical(manifest)
assert Counter(a["name"] for a in restored_manifest["artifacts"]) == Counter(artifact_names)
for artifact in restored_manifest["artifacts"]:
    name = artifact["name"]
    assert name in artifact_names
    path = OUT / name
    assert path.is_file()
    assert path.stat().st_size == artifact["size_bytes"]
    assert file_sha256(path) == artifact["sha256"]
print("Artifact integrity: PASS")
```

DictReader читает строки; проверяем заголовки, значения, исходные input_json и позицию. stat().st_size даёт размер в байтах. Реестр записывается последним после экспорта и проверок; сверяем его содержание с ожидаемым реестром и кратность имён файлов. Это проверка собственного пакета с разрешёнными именами; для чужого пакета нужны отдельная валидация схемы и защита путей. Сам manifest не хеширует себя: независимое подтверждение требует доверенного внешнего хеша или подписи. Повторное чтение и хеширование не заменяют проверку модели, единиц, формы, тестов и исходного кода.

В тренажёре спрогнозируйте результаты для неизменного файла, пустой строки, перестановки ключей, подмены типа, изменения концентрации, удаления строки. В Notebook проведите фактические эксперименты на копиях.

[Pathlib](https://docs.python.org/3.12/library/pathlib.html), [JSON](https://docs.python.org/3.12/library/json.html), [CSV](https://docs.python.org/3.12/library/csv.html), [hashlib](https://docs.python.org/3.12/library/hashlib.html), [Matplotlib](https://matplotlib.org/stable/users/explain/quick_start.html), [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259).
