# Instructor regression; run without -O.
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

    return {
        "input": record.copy(),
        "status": status,
        "reason": reason,
        "molar_mass_g_mol_used": M,
        "concentration_mol_L": c
    }

# 7 normal/metamorphic checks
c1 = concentration(1,194.19,10)
c2 = concentration(1,384.4,10)
c3 = concentration(3,558.6,25)
normal = [(c1,1/194.19/10),(c2,1/384.4/10),(c3,3/558.6/25),
          (concentration(2,194.19,10),2*c1),
          (concentration(1,194.19,20),c1/2),
          (concentration(2,194.19,20),c1),
          (concentration(volume_ml=10,mass_mg=1,molar_mass_g_mol=194.19),c1)]
for actual, expected in normal:
    assert math.isclose(actual, expected, rel_tol=1e-12, abs_tol=0)
print("normal: 7/7 PASS")

invalid = [
 ((1,194.19,0),"OUTSIDE_NUMERIC_DOMAIN"),
 ((-1,194.19,10),"OUTSIDE_NUMERIC_DOMAIN"),
 ((1,0,10),"OUTSIDE_NUMERIC_DOMAIN"),
 (("1",194.19,10),"NUMERIC_TYPE"),
 ((True,194.19,10),"NUMERIC_TYPE"),
 ((float("nan"),194.19,10),"OUTSIDE_NUMERIC_DOMAIN"),
 ((1,194.19,float("inf")),"OUTSIDE_NUMERIC_DOMAIN"),
 ((10**400,194.19,10),"OUTSIDE_NUMERIC_DOMAIN"),
 ((1,194.19,1e-323),"CONVERSION_UNDERFLOW"),
 ((1e6,194.19,1e-320),"INVALID_RESULT"),
 ((1e-320,194.19,1e6),"INVALID_RESULT"),
]
for args, reason in invalid:
    try:
        concentration(*args)
    except ValueError as exc:
        assert str(exc)==reason, (args,exc)
    else:
        raise AssertionError(args)
print("invalid: 11/11 PASS")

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
    assert before == after, (name,before,after)
    assert (after["status"],after["reason"]) == (status,reason)
    assert after["input"] is not row
print("refactoring: 15/15 PASS")
print("33/33 PASS")
