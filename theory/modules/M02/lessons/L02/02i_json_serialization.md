# JSON — как сохранить структурированные данные?

```python
import json
record = {"row_id":"R01","cid":2519,"mass_mg":1,"volume_ml":10,
          "status":"CALCULATED","concentration_mol_L":0.0005149595756733096}
text = json.dumps(record, indent=2)
print(text)
print(type(text))
restored = json.loads(text)
print(type(restored))
print(restored["cid"])
```

dumps сериализует объект в строку, loads выполняет обратное преобразование. Типы: dict→object, list→array, str→string, int/float→number, True/False→true/false, None→null. Декодер Python различает 1 и 1.0, но стандарт JSON не гарантирует такого различия во всех языках. Ключи нашей схемы строковые; не предполагаем сохранения любых типов Python. В тренажёре сравните числа, строки, bool, None и NaN.
