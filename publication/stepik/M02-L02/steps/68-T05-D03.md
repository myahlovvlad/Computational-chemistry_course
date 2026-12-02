# Чем return отличается от print?

```python
def square_print(x):
    print(x ** 2)


def square_return(x):
    return x ** 2


a = square_print(4)
b = square_return(4)
print(a)
print(b)
```

Вывод: 16, None, 16. print показывает число, но функция без явного return возвращает None. return передаёт значение вызывающему коду.

```python
c = concentration(1, 194.19, 10)
c_mmol_L = c * 1000
print(c_mmol_L)
```

Если concentration только печатает число, c будет None и умножение вызовет TypeError. В тренажёре измените x и способ реализации square; сравните вывод, возвращаемый объект и последующее умножение. Разделяйте вычисление и представление.
