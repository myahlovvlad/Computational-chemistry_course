# Instructor regression, run without -O.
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

base = {"row_id":"R01","cid":2519,"mass_mg":1.0,"volume_ml":10.0}
cases = [
 ("normal A", {}, "CALCULATED","OK"),
 ("normal B", {"cid":60823,"mass_mg":2,"volume_ml":20}, "CALCULATED","OK"),
 ("zero V", {"volume_ml":0}, "REJECTED","OUTSIDE_NUMERIC_DOMAIN"),
 ("negative m", {"mass_mg":-1}, "REJECTED","OUTSIDE_NUMERIC_DOMAIN"),
 ("missing CID", {"cid":None}, "NEEDS_CLARIFICATION","MISSING_INPUT"),
 ("missing ID", {"row_id":None}, "NEEDS_CLARIFICATION","ROW_ID_REQUIRED"),
 ("salt", {"cid":60822}, "NEEDS_CLARIFICATION","CID_OUTSIDE_SCOPE"),
 ("text", {"mass_mg":"1.0"}, "REJECTED","NUMERIC_TYPE"),
 ("bool", {"mass_mg":True}, "REJECTED","NUMERIC_TYPE"),
 ("NaN", {"mass_mg":float("nan")}, "REJECTED","OUTSIDE_NUMERIC_DOMAIN"),
 ("inf", {"volume_ml":float("inf")}, "REJECTED","OUTSIDE_NUMERIC_DOMAIN"),
 ("huge integer", {"mass_mg":10**400}, "REJECTED","OUTSIDE_NUMERIC_DOMAIN"),
 ("conversion underflow", {"volume_ml":1e-323}, "REJECTED","CONVERSION_UNDERFLOW"),
 ("overflow", {"mass_mg":1e6,"volume_ml":1e-320}, "REJECTED","INVALID_RESULT"),
 ("result underflow", {"mass_mg":1e-320,"volume_ml":1e6}, "REJECTED","INVALID_RESULT"),
]
for name, change, status, reason in cases:
    row = dict(base, **change)
    before = evaluate(row)
    after = evaluate_record(row, by_cid)
    assert before == after, (name, before, after)
    assert (after["status"], after["reason"]) == (status, reason)
print("15/15 individual PASS")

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
reports = process_batch(records, by_cid)
valid = []
rejected = []
clarification = []

for report in reports:
    if report["status"] == "CALCULATED":
        valid.append(report)
    elif report["status"] == "REJECTED":
        rejected.append(report)
    elif report["status"] == "NEEDS_CLARIFICATION":
        clarification.append(report)
    else:
        raise ValueError("UNKNOWN_STATUS")
from collections import Counter

combined = valid + rejected + clarification
assert len(combined) == len(records)
assert Counter(r["batch_pos"] for r in combined) == Counter(range(1, len(records) + 1))
assert all(r["input"] == records[r["batch_pos"] - 1] for r in combined)
assert all(r["status"] in ("CALCULATED", "REJECTED", "NEEDS_CLARIFICATION") for r in combined)
assert all(r["concentration_mol_L"] is None for r in rejected + clarification)
assert (len(valid),len(rejected),len(clarification)) == (2,2,4)
assert [r["reason"] for r in reports[-2:]] == ["DUPLICATE_ROW_ID"]*2
assert process_batch([],by_cid)==[]
assert process_batch([dict(base,row_id=[])],by_cid)[0]["reason"]=="ROW_ID_REQUIRED"
assert len(process_batch(records*100,by_cid))==800
assert all(math.isfinite(r["concentration_mol_L"]) and r["concentration_mol_L"]>0 for r in valid)
print("batch checks PASS")
