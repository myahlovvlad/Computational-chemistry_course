# Как накопить результаты и сохранить их идентичность?

```python
masses = [1.0, 2.0, 3.0]
results = []
for mass in masses:
    c = concentration(mass, 194.19, 10)
    results.append(c)
print(results)
```

append добавляет объект в конец существующего списка. Один список чисел не хранит связи с условиями. enumerate выдаёт пары счётчик–элемент, start=1 задаёт начало нумерации. Распаковка знакома из T03.

```python
results = []
for row_number, mass in enumerate(masses, start=1):
    c = concentration(mass, 194.19, 10)
    record = {
        "row_number": row_number,
        "cid": 2519,
        "mass_mg": mass,
        "volume_ml": 10.0,
        "concentration_mol_L": c
    }
    results.append(record)
```

Ожидается 0,514960; 1,029919; 1,544879 ммоль/л. Номер позиции относится к текущему порядку; постоянный row_id идентифицирует экспериментальную запись, CID — химический объект. Не путайте их.
