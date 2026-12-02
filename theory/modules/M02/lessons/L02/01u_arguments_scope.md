# Параметры, аргументы и область видимости

```python
def concentration(mass_mg, molar_mass_g_mol, volume_ml):
    mass_g = mass_mg / 1000
    volume_L = volume_ml / 1000
    amount_mol = mass_g / molar_mass_g_mol
    c = amount_mol / volume_L
    return c

caffeine = concentration(1, 194.19, 10)
istradefylline = concentration(1, 384.4, 10)
atorvastatin = concentration(2, 558.6, 20)
print(caffeine)
print(istradefylline)
print(atorvastatin)
```

Ожидаются 0,000514960; 0,000260146; 0,000179019 моль/л (округлённые ориентиры). Пока функция предполагает корректные входы.

## Позиционные и именованные аргументы

```python
c = concentration(1, 194.19, 10)
c = concentration(mass_mg=1.0, molar_mass_g_mol=194.19, volume_ml=10.0)
c = concentration(volume_ml=10.0, mass_mg=1.0, molar_mass_g_mol=194.19)
```

Все три вызова эквивалентны. Именованные аргументы явно связывают значение с параметром. Если перепутать первые два позиционных аргумента, concentration(194.19, 1, 10) даст 19.419 моль/л, несмотря на положительные числа. Тренажёр демонстрирует сопоставление; происхождение значения всё равно проверяет исследователь.

## Область видимости

```python
def mg_to_g(mass_mg):
    mass_g = mass_mg / 1000
    return mass_g

result = mg_to_g(5.0)
print(result)
```

0.005. mass_g — локальное имя; result получает возвращённое значение. В свежем ядре отдельно выполните намеренно ошибочный print(mass_g): ожидается NameError, если глобальное имя не было создано. В старом ядре может быть одноимённая глобальная переменная. Передавайте необходимые величины явно и контролируйте состояние Notebook.
