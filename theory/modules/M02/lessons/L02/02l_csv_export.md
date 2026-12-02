# CSV — как представить отчёт в табличном виде?

CSV содержит заголовок и строки. Запятые внутри текста требуют экранирования; split(",") не универсальный CSV-парсер. Используем модуль csv. Первые девять столбцов — отображение, input_json — полное подготовленное исходное значение с типами и наличием ключей.

```python
import csv

fields = ["batch_pos", "row_id", "cid", "mass_mg", "volume_ml",
          "status", "reason", "molar_mass_g_mol_used",
          "concentration_mol_L", "input_json"]

def cell(value):
    if value is None:
        return ""
    if type(value) is dict:
        return value["nonfinite_float"]
    return str(value)

def csv_row(report):
    inp = report["input"]
    row = {}
    for key in ("row_id", "cid", "mass_mg", "volume_ml"):
        row[key] = cell(inp.get(key))
    for key in ("batch_pos", "status", "reason", "molar_mass_g_mol_used",
                "concentration_mol_L"):
        row[key] = cell(report[key])
    row["input_json"] = canonical(inp)
    return row

csv_rows = [csv_row(r) for r in normalized_reports]
csv_path = OUT / "reports.csv"
with csv_path.open("w", encoding="utf-8", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    writer.writerows(csv_rows)
```

cell превращает скаляры в строки, None — в пустую ячейку, маркированное неконечное число — в его обозначение. csv_row разворачивает поля отчёта. with закрывает ресурс, "w" означает запись с перезаписью, newline="" делегирует переносы модулю csv, DictWriter связывает словари с заголовками, writeheader пишет заголовок, writerows — строки. DictReader при обычном чтении возвращает строки ячеек; типы требуют отдельного соглашения. input_json отличает отсутствующий ключ и None; основным структурированным источником остаётся reports.json.

В тренажёре переключите фильтр и единицы отображения, скопируйте полный CSV. Для произвольного пользовательского текста при открытии в Excel отдельно учитывайте риск интерпретации ячеек как формул; наш пример контролируемый. Не открывайте недоверенный CSV как исполняемые формулы.
