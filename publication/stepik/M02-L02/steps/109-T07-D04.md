# Формируем полный исследовательский отчёт

Используйте records из T06 и его функции concentration/evaluate_record/process_batch. ROOT и OUT определены ранее. Извлекаем M из тех же байтов источника, для которых вычислен SHA-256. 

```python
import hashlib
import sys

source_path = ROOT / "practicuum/shared/data/compounds.json"
source_bytes = source_path.read_bytes()
source_sha256 = hashlib.sha256(source_bytes).hexdigest()
compounds = json.loads(source_bytes.decode("utf-8"))

allowed_cids = (2519, 5311037, 60823)
by_cid = {}
for compound_record in compounds:
    cid = compound_record["cid"]
    if type(cid) is not int:
        raise ValueError("SOURCE_CID_TYPE")
    if cid in allowed_cids:
        if cid in by_cid:
            raise ValueError("DUPLICATE_SOURCE_CID")
        M = compound_record["molecular_weight_g_mol"]
        if type(M) not in (int, float) or not (0 < M <= 1e6):
            raise ValueError("INVALID_SOURCE_MOLAR_MASS")
        by_cid[cid] = M
if set(by_cid) != set(allowed_cids):
    raise ValueError("MISSING_SOURCE_CID")
```

Проверяем целочисленный CID, уникальность выбранных карточек, положительный конечный M в техническом диапазоне и наличие всех разрешённых карточек. Это не подтверждение химической истинности PubChem.

```python
input_snapshot = canonical([normalize_input(r) for r in records])
input_sha256 = hashlib.sha256(input_snapshot.encode("utf-8")).hexdigest()

reports = process_batch(records, by_cid)
assert canonical([normalize_input(r) for r in records]) == input_snapshot

def normalized_report(report):
    result = report.copy()
    result["input"] = normalize_input(report["input"])
    return result

normalized_reports = [normalized_report(r) for r in reports]
original_inputs = json.loads(input_snapshot)

from collections import Counter
assert all(type(r["batch_pos"]) is int for r in normalized_reports)
assert Counter(r["batch_pos"] for r in normalized_reports) == Counter(range(1, len(original_inputs) + 1))
assert all(canonical(r["input"]) == canonical(original_inputs[r["batch_pos"] - 1])
           for r in normalized_reports)

for r in normalized_reports:
    if r["status"] == "CALCULATED":
        c = r["concentration_mol_L"]
        assert type(c) in (int, float) and math.isfinite(c) and c > 0
    else:
        assert r["status"] in ("REJECTED", "NEEDS_CLARIFICATION")
        assert r["concentration_mol_L"] is None

packet = {
    "schema_version": 1,
    "result_kind": "calculated",
    "source": {"path": "practicuum/shared/data/compounds.json",
               "sha256": source_sha256},
    "input_snapshot_sha256": input_sha256,
    "python_version": sys.version.split()[0],
    "units": {"mass_mg": "mg", "volume_ml": "mL",
              "molar_mass_g_mol_used": "g/mol", "concentration_mol_L": "mol/L"},
    "inputs": original_inputs,
    "reports": normalized_reports
}
json_path = OUT / "reports.json"
json_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2,
                                allow_nan=False), encoding="utf-8")
```

input_snapshot — строка, независимая от дальнейших изменений списка. Снимок проверяется после обработки. Позиции, исходные значения и статус контролируются до записи. Метаданные: schema_version, result_kind, источник и его SHA-256, хеш снимка, Python, единицы, inputs и reports. Для полного повторения также сохраните Notebook и версию кода; хеш данных не идентифицирует алгоритм. assert — техническая проверка при запуске без -O; обязательный рабочий контроль требует явного отказа.

write_text пишет UTF-8; indent=2 форматирует текст, не округляет числа. В тренажёре просмотрите восемь отчётов и обратите внимание: null концентрации — не ноль.
