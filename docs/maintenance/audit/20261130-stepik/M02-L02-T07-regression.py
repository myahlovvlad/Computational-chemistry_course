# Instructor regression: python script, without -O, requires matplotlib.
import csv
import hashlib
import json
import sys
import tempfile
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import math


def concentration(mass_mg, molar_mass_g_mol, volume_ml):
    """Рассчитать молярную концентрацию в моль/л."""

    if (
        type(mass_mg) not in (int, float)
        or type(molar_mass_g_mol) not in (int, float)
        or type(volume_ml) not in (int, float)
    ):
        raise ValueError("NUMERIC_TYPE")

    if not (
        0 < mass_mg <= 1e6
        and 0 < molar_mass_g_mol <= 1e6
        and 0 < volume_ml <= 1e6
    ):
        raise ValueError("OUTSIDE_NUMERIC_DOMAIN")

    mass_g = mass_mg / 1000
    volume_L = volume_ml / 1000

    if mass_g == 0 or volume_L == 0:
        raise ValueError("CONVERSION_UNDERFLOW")

    candidate = (mass_g / molar_mass_g_mol) / volume_L

    if not math.isfinite(candidate) or candidate <= 0:
        raise ValueError("INVALID_RESULT")

    return candidate

by_cid = {
    2519: 194.19,
    5311037: 384.4,
    60823: 558.6
}
def evaluate(record):
    row_id = record.get("row_id")
    cid = record.get("cid")
    mass = record.get("mass_mg")
    volume = record.get("volume_ml")

    c = None
    M = None

    if type(row_id) is not str or not row_id.strip():
        status = "NEEDS_CLARIFICATION"
        reason = "ROW_ID_REQUIRED"

    elif cid is None or mass is None or volume is None:
        status = "NEEDS_CLARIFICATION"
        reason = "MISSING_INPUT"

    elif type(cid) is not int:
        status = "REJECTED"
        reason = "CID_TYPE"

    elif cid not in by_cid:
        status = "NEEDS_CLARIFICATION"
        reason = "CID_OUTSIDE_SCOPE"

    elif type(mass) not in (int, float) or type(volume) not in (int, float):
        status = "REJECTED"
        reason = "NUMERIC_TYPE"

    elif not (0 < mass <= 1e6 and 0 < volume <= 1e6):
        status = "REJECTED"
        reason = "OUTSIDE_NUMERIC_DOMAIN"

    else:
        M = by_cid[cid]

        mass_g = mass / 1000
        volume_L = volume / 1000

        if mass_g == 0 or volume_L == 0:
            status = "REJECTED"
            reason = "CONVERSION_UNDERFLOW"

        else:
            candidate = (mass_g / M) / volume_L

            if not math.isfinite(candidate) or candidate <= 0:
                status = "REJECTED"
                reason = "INVALID_RESULT"

            else:
                c = candidate
                status = "CALCULATED"
                reason = "OK"

    report = {
        "input": record.copy(),
        "status": status,
        "reason": reason,
        "molar_mass_g_mol_used": M,
        "concentration_mol_L": c
    }
    return report

def evaluate_record(record, by_cid):
    row_id = record.get("row_id")
    cid = record.get("cid")
    mass = record.get("mass_mg")
    volume = record.get("volume_ml")

    c = None
    M = None

    if type(row_id) is not str or not row_id.strip():
        status = "NEEDS_CLARIFICATION"
        reason = "ROW_ID_REQUIRED"
    elif cid is None or mass is None or volume is None:
        status = "NEEDS_CLARIFICATION"
        reason = "MISSING_INPUT"
    elif type(cid) is not int:
        status = "REJECTED"
        reason = "CID_TYPE"
    elif cid not in by_cid:
        status = "NEEDS_CLARIFICATION"
        reason = "CID_OUTSIDE_SCOPE"
    else:
        selected_M = by_cid[cid]
        try:
            c = concentration(mass, selected_M, volume)
        except ValueError as error:
            reason = str(error)
            if reason not in (
                "NUMERIC_TYPE", "OUTSIDE_NUMERIC_DOMAIN",
                "CONVERSION_UNDERFLOW", "INVALID_RESULT"
            ):
                raise
            status = "REJECTED"
            if reason in ("CONVERSION_UNDERFLOW", "INVALID_RESULT"):
                M = selected_M
        else:
            M = selected_M
            status = "CALCULATED"
            reason = "OK"

    return {
        "input": record.copy(),
        "status": status,
        "reason": reason,
        "molar_mass_g_mol_used": M,
        "concentration_mol_L": c
    }

def process_batch(records, by_cid):
    counts = {}
    for record in records:
        row_id = record.get("row_id")
        if type(row_id) is str and row_id.strip():
            counts[row_id] = counts.get(row_id, 0) + 1

    reports = []
    for batch_pos, record in enumerate(records, start=1):
        row_id = record.get("row_id")
        if type(row_id) is str and counts.get(row_id, 0) > 1:
            report = {
                "input": record.copy(),
                "status": "NEEDS_CLARIFICATION",
                "reason": "DUPLICATE_ROW_ID",
                "molar_mass_g_mol_used": None,
                "concentration_mol_L": None
            }
        else:
            report = evaluate_record(record, by_cid)
        report["batch_pos"] = batch_pos
        reports.append(report)
    return reports

def normalize_input(record):
    result = {}
    for key, value in record.items():
        if type(key) is not str:
            raise ValueError("INPUT_KEY_TYPE")
        if type(value) is float and not math.isfinite(value):
            result[key] = {"nonfinite_float": str(value)}
        elif value is None or type(value) in (str, int, float, bool):
            result[key] = value
        else:
            raise ValueError("INPUT_NOT_FLAT_SCALAR")
    return result

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "programm/course.json").is_file())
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
records = [
    {"row_id": "R01", "cid": 2519, "mass_mg": 1, "volume_ml": 10},
    {"row_id": "R02", "cid": 5311037, "mass_mg": 1, "volume_ml": 10},
    {"row_id": "R03", "cid": 2519, "mass_mg": 1, "volume_ml": 0},
    {"row_id": "R04", "cid": 5311037, "mass_mg": -1, "volume_ml": 10},
    {"row_id": "R05", "cid": 99999999, "mass_mg": 1, "volume_ml": 10},
    {"row_id": "R06", "cid": None, "mass_mg": 1, "volume_ml": 10},
    {"row_id": "R07", "cid": 2519, "mass_mg": 1, "volume_ml": 10},
    {"row_id": "R07", "cid": 2519, "mass_mg": 1, "volume_ml": 20},
]
records += [
    {"row_id":"R08","cid":2519,"volume_ml":10},
    {"row_id":"R09","cid":2519,"mass_mg":None,"volume_ml":10},
    {"row_id":"R10","cid":2519,"mass_mg":"nan","volume_ml":10},
    {"row_id":"R11","cid":2519,"mass_mg":float("nan"),"volume_ml":10},
]
with tempfile.TemporaryDirectory() as tmp:
    OUT = Path(tmp)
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

    valid = [r for r in normalized_reports if r["status"] == "CALCULATED"]
    labels = []
    values = []
    for report in valid:
        inp = report["input"]
        labels.append(f'{report["batch_pos"]} / CID {inp["cid"]}')
        concentration_mmol_L = report["concentration_mol_L"] * 1000
        if not math.isfinite(concentration_mmol_L):
            raise ValueError("PLOT_UNIT_OVERFLOW")
        values.append(concentration_mmol_L)
    if not valid:
        raise ValueError("NO_CALCULATED_ROWS")
    fig_comparison, ax = plt.subplots(figsize=(7, 4))
    ax.bar(labels, values)
    ax.set_ylabel("Концентрация, ммоль/л")
    ax.set_xlabel("Позиция / CID")
    ax.set_title(f"Расчётные записи: {len(valid)} из {len(normalized_reports)}")
    ax.set_ylim(bottom=0)
    fig_comparison.tight_layout()
    fig_comparison.savefig(OUT / "concentrations.png", dpi=150, bbox_inches="tight")
    fig_comparison.savefig(OUT / "concentrations.svg", bbox_inches="tight")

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
    assert len(restored_rows) == len(records) == 12
    assert len({canonical(normalize_input(x)) for x in [{},{"mass_mg":None},{"mass_mg":0},{"mass_mg":"nan"},{"mass_mg":float("nan")},{"mass_mg":float("inf")},{"mass_mg":float("-inf")},{"mass_mg":True},{"mass_mg":1},{"mass_mg":1.0}]}) == 10
    raw = json_path.read_bytes()
    modified = raw + b"\n"
    assert hashlib.sha256(raw).digest() != hashlib.sha256(modified).digest()
    assert canonical(json.loads(raw)) == canonical(json.loads(modified))
    changed = json.loads(raw)
    changed["reports"][0]["input"]["mass_mg"] = True
    assert canonical(changed) != canonical(packet)
    changed = json.loads(raw)
    changed["reports"].pop()
    assert canonical(changed) != canonical(packet)
    changed = json.loads(raw)
    changed["reports"][0]["concentration_mol_L"] *= 2
    assert canonical(changed) != canonical(packet)
    changed = json.loads(raw)
    changed["units"]["concentration_mol_L"] = "mmol/L"
    assert canonical(changed) != canonical(packet)
    assert (OUT/"concentrations.png").read_bytes().startswith(b"\x89PNG")
    assert "<svg" in (OUT/"concentrations.svg").read_text(encoding="utf-8")
    plt.close(fig_comparison)
print("T07 export regression PASS")
