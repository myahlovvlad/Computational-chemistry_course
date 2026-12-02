# Объединяем вычислительную и исследовательскую функции

Используйте concentration() из T05 без изменений. Теперь формула существует в одном месте. evaluate_record отвечает за проверку ID, CID и области модели и преобразует ожидаемые численные отказы в отчёт.

```python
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
```

Поиск M только после проверки CID. Самостоятельный raise повторно инициирует текущее исключение при неизвестном коде причины. При отказе типов/диапазона M остаётся None, при отказе на этапе преобразования или расчёта сохраняется выбранная M — совместимость с T04/T05. Справочник заранее проверен, record — плоский словарь, единицы согласованы. Для произвольной конфигурации нужен отдельный контроль справочника.

```python
by_cid = {2519: 194.19, 5311037: 384.4, 60823: 558.6}
record_1 = {"row_id":"R01","cid":2519,"mass_mg":1.0,"volume_ml":10.0}
record_2 = {"row_id":"R02","cid":2519,"mass_mg":1.0,"volume_ml":0.0}
record_3 = {"row_id":"R03","cid":60822,"mass_mg":2.0,"volume_ml":20.0}
print(evaluate_record(record_1, by_cid)["status"])
print(evaluate_record(record_2, by_cid)["status"])
print(evaluate_record(record_3, by_cid)["status"])
```

CALCULATED, REJECTED, NEEDS_CLARIFICATION. Повторите регрессионные сценарии T04: статусы, причины, выбранная M, результаты и сохранность входа.
