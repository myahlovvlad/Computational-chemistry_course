# Instructor-only author regression. Run without -O from repository root.
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "programm/course.json").is_file())
DATA = ROOT / "practicuum/shared/data"
xml_path = DATA / "source-responses/hplc_article.xml"
tree = ET.parse(xml_path)
root = tree.getroot()
print(root.tag)

table_id = "molecules-18-02469-t001"
table_wrap = root.find(f".//table-wrap[@id='{table_id}']")
if table_wrap is None:
    raise ValueError("TABLE_NOT_FOUND")
print(table_wrap.findtext("label"))
headers = []
for cell in table_wrap.findall("./table/thead/tr")[-1].findall("th"):
    text = "".join(cell.itertext()).strip()
    headers.append(text)
print(headers)

xml_rows = []
for tr in table_wrap.findall("./table/tbody/tr"):
    values = []
    for td in tr.findall("td"):
        value = "".join(td.itertext()).strip()
        values.append(value)
    xml_rows.append(values)
print(len(xml_rows))
print(xml_rows[0])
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
positions = list(range(1, len(xml_rows) + 1))
comparison = []
for position in positions:
    xml_row = xml_rows[position - 1]
    csv_row = csv_rows[position - 1]
    if len(xml_row) != len(headers):
        raise ValueError("XML_ROW_WIDTH")
    if None in csv_row or any(csv_row[field] is None for field in csv_headers):
        raise ValueError("CSV_ROW_WIDTH")
    for index, xml_header in enumerate(headers):
        csv_field = column_mapping[xml_header]
        source_text = xml_row[index]
        target_text = csv_row[csv_field]
        equal = parse_number(source_text) == parse_number(target_text)
        comparison.append({
            "position": position, "xml_header": xml_header,
            "csv_field": csv_field, "xml_value": source_text,
            "csv_value": target_text, "match": equal
        })
differences = [row for row in comparison if not row["match"]]
print("Проверено:", len(comparison))
print("Расхождений:", len(differences))
assert len(xml_rows)==len(csv_rows)==20
assert len(comparison)==200 and not differences
central=[i for i,r in enumerate(xml_rows,1) if tuple(map(parse_number,r[:3]))==(Decimal(65),Decimal(35),Decimal(1))]
assert len(central)==6
assert parse_number(xml_rows[1][3])-parse_number(xml_rows[0][3])==Decimal("0.005")
assert parse_number("1")==parse_number("1.0")
for value in ("", "NaN", "Infinity", "ND"):
    try:
        parse_number(value)
    except ValueError:
        pass
    else:
        raise AssertionError(value)
import hashlib, json
prov=json.loads((DATA/"hplc_provenance.json").read_text(encoding="utf-8"))
assert hashlib.sha256(xml_path.read_bytes()).hexdigest()==prov["source_xml_sha256"], "XML SHA256 mismatch; investigate, do not update blindly"
assert prov["columns"]==csv_headers and prov["records"]==len(xml_rows) and prov["table_id"]==table_id
print("T09 200/200, six central points, source SHA256 PASS")
