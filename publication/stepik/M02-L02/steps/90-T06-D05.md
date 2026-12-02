# Как организовать пакетную обработку?

Первые четыре строки — условия A; ещё четыре — контрольные сценарии. CID 99999999 отсутствует в локальном разрешённом справочнике, это не утверждение о всей PubChem.

```python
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
```

Простой обход:

```python
reports = []
for record in records:
    report = evaluate_record(record, by_cid)
    reports.append(report)
```

Индивидуальная функция не видит коллизии ID. Подсчитаем кратность:

```python
counts = {}
for record in records:
    row_id = record.get("row_id")
    if type(row_id) is str and row_id.strip():
        counts[row_id] = counts.get(row_id, 0) + 1
print(counts)
```

get(row_id,0) даёт текущий счётчик либо 0. R07 встречается дважды. Обе строки требуют уточнения, ни одна не удаляется. ID сравниваются буквально, без неявной нормализации.

```python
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
```

Два прохода: подсчёт ID, затем обработка. batch_pos — позиция в конкретном запуске, не постоянный ID. На каждый вход один отчёт при штатном завершении. Неожиданная ошибка останавливает обработку; нельзя объявлять неполный пакет завершённым. Контракт: список плоских словарей и проверенный справочник. Коллизия ID имеет приоритет над индивидуальным расчётом.

```python
reports = process_batch(records, by_cid)
```

В тренажёре выполните обработку восьми строк, проверьте фильтры отчётов. Ожидается 2/2/4. Фильтр отображения не удаляет отчёты.
