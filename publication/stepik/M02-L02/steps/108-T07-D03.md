# Что делать с NaN, Infinity и отсутствующими значениями?

Стандарт JSON не допускает числовые NaN/Infinity. Python по умолчанию может записывать нестандартные литералы. Намеренно ошибочный пример выполните отдельно:

```python
record = {"row_id":"R08","cid":2519,"mass_mg":float("nan"),"volume_ml":10}
json.dumps(record, allow_nan=False)
```

Ожидается ValueError. Не заменяйте отсутствующий ключ, None, ноль, строку "nan" и числовой NaN одним значением. Для плоских словарей с ключами str и скалярными значениями введём маркированное представление.

```python
import math
import json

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
```

nan, inf, -inf представлены объектами с ключом nonfinite_float. Вложенные исходные значения запрещены контрактом, поэтому маркер не конфликтует с допустимым входом. Сохраняется категория особого числа, не его битовый payload. Это собственная схема, не стандартный JSON-механизм.

items() даёт пары ключ–значение. ensure_ascii=False сохраняет читаемый Unicode; sort_keys=True упорядочивает ключи; separators убирает необязательные пробелы; allow_nan=False запрещает нестандартные числа. Сравните:

```python
print(1 == True)
print(1 == 1.0)
print(canonical({"mass_mg":1}))
print(canonical({"mass_mg":True}))
print(canonical({"mass_mg":1.0}))
```

Обычное равенство True в обоих случаях; строки отличаются. canonical — стабильное представление для нашей схемы в Python, не универсальный стандарт канонизации. В тренажёре проверьте потерю информации при сведении разных состояний к null.
