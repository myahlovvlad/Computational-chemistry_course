# Разработка алгоритма принятия решений

| Статус | Значение | Действие |
|---|---|---|
| CALCULATED | Расчёт выполнен | Сохранить результат и условия |
| REJECTED | Нарушен контракт | Сохранить причину |
| NEEDS_CLARIFICATION | Недостаточно сведений или вне области модели | Запросить уточнение |

CALCULATED не доказывает экспериментальное приготовление.

## Почему конечных входов недостаточно?

```python
import math
a = 1e308
b = 1e-308
print(math.isfinite(a))
print(math.isfinite(b))
result = a / b
print(result)
print(math.isfinite(result))
```

True, True, inf, False на обычном CPython binary64. Переполнение (overflow) — превышение представимого диапазона.

```python
value = 1e-323
result = value / 1000
print(result)
```

0.0. Потеря представимости при исчезновении порядка (underflow). Это технические тесты, не лабораторные условия.

## Ориентировка

Запись → проверка обязательных полей → область CID → типы → числовая область → преобразование → проверка результата → протокол. При первом нарушении выбираем статус и сохраняем причину. Иные задачи требуют иных критериев.

## Реализация

Справочник содержит три заранее разрешённые карточки из compounds.json. Для этого демонстрационного примера M фиксирована и положительна; не принимаем произвольную молярную массу. Вход — плоский словарь с заранее согласованными единицами мг и мл. Не проверяются неизвестные поля и уникальность row_id между несколькими записями; это появится позднее.

```python
import math

by_cid = {
    2519: 194.19,
    5311037: 384.4,
    60823: 558.6
}

record = {
    "row_id": "R01",
    "cid": 2519,
    "mass_mg": 1.0,
    "volume_ml": 10.0
}
```

```python
row_id = record.get("row_id")
cid = record.get("cid")
mass = record.get("mass_mg")
volume = record.get("volume_ml")

c = None
M = None
```

Изначально c и M неизвестны, поэтому None, а не ноль.

```python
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
```

| Выражение | Назначение |
|---|---|
| not row_id.strip() | Выявить пустой или пробельный ID |
| cid not in by_cid | CID вне разрешённой области |
| type(mass) not in (int, float) | Отклонить неподходящий тип |
| 0 < mass <= 1e6 | Ограниченная числовая область |
| mass_g == 0 | Обнаружить исчезновение положительной массы |
| math.isfinite(candidate) | Проверить конечность результата |
| candidate <= 0 | Отклонить неположительный результат |

Верхняя граница 10⁶ мг и мл — назначенный технический предел этой учебной реализации, не норматив. Сравнение диапазона исключает NaN и бесконечности и не преобразует огромные int во float до проверки. Проверка фиксирует первое нарушение, не исчерпывающий список.

## Протокол

```python
report = {
    "input": record.copy(),
    "status": status,
    "reason": reason,
    "molar_mass_g_mol_used": M,
    "concentration_mol_L": c
}
print(report)
```

Ожидается CALCULATED, OK, M=194.19, c=0.0005149595756733096 моль/л. При отказе c=None; исходный плоский словарь сохранён отдельно. Пока протокол находится в памяти; строгий JSON не допускает NaN/Infinity, политика сериализации будет в T07.

В тренажёре T04-decisions.html предскажите решение каждого из 12 входных сценариев, затем проверьте этап остановки, статус, причину и концентрацию. HTML иллюстрирует заданные сценарии на JavaScript, не исполняет Python. Для проверки в CPython повторите рабочие ячейки с изменёнными входами. 

[Условия](https://docs.python.org/3.12/tutorial/controlflow.html), [логические операции](https://docs.python.org/3.12/library/stdtypes.html#boolean-operations-and-or-not), [math](https://docs.python.org/3.12/library/math.html), [float](https://docs.python.org/3.12/tutorial/floatingpoint.html).
