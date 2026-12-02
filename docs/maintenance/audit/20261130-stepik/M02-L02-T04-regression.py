import math

by_cid = {
    2519: 194.19,
    5311037: 384.4,
    60823: 558.6
}

# Regression harness; functions and loops are instructor-only here.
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
    out = evaluate(row)
    assert (out["status"],out["reason"]) == (status,reason), (name,out)
    assert (out["concentration_mol_L"] is not None) == (status=="CALCULATED")
    assert out["input"] == row and out["input"] is not row
    if status=="CALCULATED":
        assert math.isclose(out["concentration_mol_L"], row["mass_mg"]/by_cid[row["cid"]]/row["volume_ml"], rel_tol=1e-12)
    print(name, status, reason, out["concentration_mol_L"])
print("15/15 PASS")
