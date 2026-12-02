# Как объединить несколько условий?

Для ненулевого раствора при выбранной модели нужны положительные конечные m, M, V.

~~~python
mass_mg = 1.0
molar_mass = 194.19
volume_ml = 10.0
print(mass_mg > 0 and molar_mass > 0 and volume_ml > 0)
~~~

True. and — «И», для логических операндов истинны все условия. or — «ИЛИ», достаточно одного истинного условия.

~~~python
mass_mg = 1.0
volume_ml = 0.0
invalid = mass_mg <= 0 or volume_ml <= 0
print(invalid)
valid = True
print(not valid)
~~~

True, False. not инвертирует истинность.

| A | B | A and B | A or B | not A |
|---|---|---|---|---|
| False | False | False | False | True |
| False | True | False | True | True |
| True | False | False | True | False |
| True | True | True | True | False |

В тренажёре исследуйте все комбинации и конъюнкцию трёх требований. В Python and/or могут возвращать операнды, не только bool; здесь операнды — логические условия.

## Почему порядок важен?

Намеренно ошибочный пример — отдельно, не в рабочем сквозном Notebook.

~~~python
volume_ml = None
print(volume_ml > 0)
~~~

Ожидается TypeError. Сначала проверим наличие:

~~~python
volume_ml = None
valid = volume_ml is not None and volume_ml > 0
print(valid)
~~~

False. and вычисляет правую часть только если левая истинна. Это сокращённое вычисление; or прекращается после истинного операнда. Эта проверка ещё не защищает от строки "10". Далее установим контракт типов.
