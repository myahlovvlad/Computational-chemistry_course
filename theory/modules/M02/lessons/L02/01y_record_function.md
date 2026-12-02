# Как превратить алгоритм T04 в исследовательскую функцию?

concentration отвечает за численную модель; evaluate_record — за химическую идентичность, решение и структурированный отчёт. Рефакторинг — изменение организации кода без запланированного изменения поведения.

```python
import math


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
```

Вход record — плоский словарь; by_cid — заранее проверенный справочник допустимых положительных конечных M. Не используйте произвольный справочник. Сохранена логика T04, в том числе причина первого нарушения и None при отсутствии концентрации.

```python
by_cid = {2519: 194.19, 5311037: 384.4, 60823: 558.6}
record_1 = {"row_id": "R01", "cid": 2519, "mass_mg": 1.0, "volume_ml": 10.0}
record_2 = {"row_id": "R02", "cid": 2519, "mass_mg": 1.0, "volume_ml": 0.0}
report_1 = evaluate_record(record_1, by_cid)
report_2 = evaluate_record(record_2, by_cid)
print(report_1["status"])
print(report_2["status"])
print(report_2["reason"])
```

CALCULATED, REJECTED, OUTSIDE_NUMERIC_DOMAIN. При каждом вызове формируется отдельный отчёт. Численная процедура временно дублируется; T06 устранит дублирование вызовом concentration и обработкой ожидаемого исключения.

[Определение функций](https://docs.python.org/3.12/tutorial/controlflow.html#defining-functions), [исключения](https://docs.python.org/3.12/tutorial/errors.html), [assert](https://docs.python.org/3.12/reference/simple_stmts.html#the-assert-statement), [unittest](https://docs.python.org/3.12/library/unittest.html).
