# Как сравнить первичный источник и CSV?

```python
import csv
csv_path = DATA / "atorvastatin_hplc_table1.csv"
with csv_path.open(encoding="utf-8", newline="") as stream:
    reader = csv.DictReader(stream)
    csv_headers = reader.fieldnames
    csv_rows = list(reader)
print(len(csv_rows))

column_mapping = {
    "x1 (%)": "acetonitrile_percent",
    "x2 (°C)": "column_temperature_C",
    "x3 (mL min−1)": "flow_mL_min",
    "Rt p-ATO": "retention_p_ATO_min",
    "Rt ATO-l": "retention_ATO_lactone_min",
    "Sym p-ATO": "symmetry_p_ATO",
    "Sym o-ATO": "symmetry_o_ATO",
    "Sym ATO": "symmetry_ATO",
    "Sym ATO-l": "symmetry_ATO_lactone",
    "RRt p-ATO": "relative_retention_p_ATO",
}
if headers != list(column_mapping):
    raise ValueError("XML_HEADER_MISMATCH")
if csv_headers != list(column_mapping.values()):
    raise ValueError("CSV_HEADER_MISMATCH")
if len(xml_rows) != len(csv_rows):
    raise ValueError("ROW_COUNT_MISMATCH")
```

Проверка количества необходима, но недостаточна. column_mapping задаёт смысловое соответствие и порядок. DictReader читает строки как словари.

Строки "1" и "1.0" различны, но Decimal("1") == Decimal("1.0") истинно. Decimal создаётся непосредственно из десятичного текста; не преобразуйте сначала в float. Исходную запись сохраняйте отдельно: численное равенство не означает одинаковый формат или точность представления.

```python
from decimal import Decimal, InvalidOperation

def parse_number(text):
    normalized = text.strip().replace("−", "-")
    if not normalized:
        raise ValueError("MISSING_VALUE")
    try:
        number = Decimal(normalized)
    except InvalidOperation as error:
        raise ValueError("INVALID_NUMBER") from error
    if not number.is_finite():
        raise ValueError("NONFINITE_NUMBER")
    return number
```

strip убирает внешние пробелы, replace нормализует Unicode-минус. InvalidOperation — ошибка десятичного преобразования, raise ... from error сохраняет причинную связь. is_finite проверяет конечность. Пустой текст, NaN и Infinity не становятся нулём. ND, N/A и прочерк требуют правил конкретного источника. В тренажёре сравните текст и численное значение.
