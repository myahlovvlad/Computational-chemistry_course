# Как доказать, что записи не потерялись?

```python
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
```

Ожидается 2, 2, 4. Эквивалентный отбор (при уже проверенных статусах):

```python
valid = [r for r in reports if r["status"] == "CALCULATED"]
rejected = [r for r in reports if r["status"] == "REJECTED"]
clarification = [r for r in reports if r["status"] == "NEEDS_CLARIFICATION"]
```

Списковое включение: выражение результата, for, условие if. Новый список не создаёт независимые копии словарей.

```python
expected = ["R01", "R02", "R02", "R03"]
actual = ["R01", "R02", "R03", "R03"]
print(len(expected) == len(actual))
print(set(expected) == set(actual))
from collections import Counter
print(Counter(expected) == Counter(actual))
```

True, True, False. set сохраняет уникальные элементы, Counter — их кратность. Измените порядок, удалите или продублируйте запись в тренажёре.

```python
from collections import Counter

combined = valid + rejected + clarification
assert len(combined) == len(records)
assert Counter(r["batch_pos"] for r in combined) == Counter(range(1, len(records) + 1))
assert all(r["input"] == records[r["batch_pos"] - 1] for r in combined)
assert all(r["status"] in ("CALCULATED", "REJECTED", "NEEDS_CLARIFICATION") for r in combined)
assert all(r["concentration_mol_L"] is None for r in rejected + clarification)
```

Генераторное выражение предоставляет элементы по мере запроса без промежуточного списка. all проверяет все условия, для пустой последовательности True: поэтому проверяйте также ожидаемое число входов. Сравнение input проверяет значения плоских словарей в памяти, но обычное равенство Python не различает некоторые численно равные типы (например 1 и True), и NaN требует специальной политики при повторном чтении. Для строгого контроля типов и неизменности снимка будем использовать явно типизированное представление и хеши в T07. Сравнение с текущей изменённой коллекцией не доказывает неизменность исходника; сохраняйте исходную версию.

Инварианты: количество, кратность позиций, соответствие входов, разрешённые статусы, None для отказов, конечная положительная концентрация для CALCULATED. assert используется для технических тестов без -O, не как обязательная рабочая защита. Пустой пакет допустим только если это предусмотрено задачей.

[Циклы](https://docs.python.org/3.12/tutorial/controlflow.html), [исключения](https://docs.python.org/3.12/tutorial/errors.html), [структуры](https://docs.python.org/3.12/tutorial/datastructures.html), [Counter](https://docs.python.org/3.12/library/collections.html#collections.Counter).
