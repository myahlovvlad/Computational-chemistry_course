# Как организовать молекулярные данные?

~~~python
compounds = [
    {"name": "istradefylline", "cid": 5311037,
     "formula": "C20H24N4O4", "molecular_weight_g_mol": 384.4},
    {"name": "caffeine", "cid": 2519,
     "formula": "C8H10N4O2", "molecular_weight_g_mol": 194.19}
]
molar_mass = compounds[1]["molecular_weight_g_mol"]
print(molar_mass)
~~~

Список содержит словари. Индекс 1 выбирает вторую запись, ключ — свойство. Ожидается 194.19.

## Читаем закреплённый файл

Запустите Notebook с рабочим каталогом в корне курса.

~~~python
import json
from pathlib import Path
path = Path("practicuum/shared/data/compounds.json")
compounds = json.loads(path.read_text(encoding="utf-8"))
print(type(compounds))
print(len(compounds))
print(type(compounds[0]))
~~~

json — стандартный модуль; Path представляет путь; read_text читает UTF-8; loads преобразует JSON-текст в объекты Python; type и len проверяют структуру. Ожидается list, 7, dict.

| Индекс | Вещество | CID | Молярная масса, г/моль |
|---:|---|---:|---:|
| 0 | istradefylline | 5311037 | 384.4 |
| 1 | caffeine | 2519 | 194.19 |
| 2 | theophylline | 2153 | 180.16 |
| 3 | theobromine | 5429 | 180.16 |
| 4 | atorvastatin | 60823 | 558.6 |
| 5 | atorvastatin_calcium | 60822 | 1155.3 |
| 6 | atorvastatin_lactone | 6483036 | 540.6 |

Данные представляют закреплённые карточки, не измерения лабораторных образцов.

## Индекс или идентификатор?

Положение записи может измениться при сортировке. CID идентифицирует запись PubChem, но не экземпляр образца или отдельное измерение. В тренажёре выберите истрадефиллин по индексу 0, обратите порядок; затем повторите по CID.

~~~python
istradefylline = {"cid": 5311037, "molecular_weight_g_mol": 384.4}
caffeine = {"cid": 2519, "molecular_weight_g_mol": 194.19}
by_cid = {5311037: istradefylline, 2519: caffeine}
record = by_cid[2519]
print(record["molecular_weight_g_mol"])
~~~

194.19. Ключи уникальны: повторный ключ заменяет предыдущее значение. Для уникальных карточек допустим индекс по CID после проверки уникальности. Для нескольких расчётов одного вещества требуется собственный row_id, а не только CID.

## Конструктор расчётной записи

В тренажёре выберите соединение, массу и конечный объём; вычислите c=m/(MV) с переводом единиц. Получите JSON с row_id, cid, mass_mg, molar_mass_g_mol, volume_ml, concentration_mol_L, result_kind=calculated. Скопируйте только в личную рабочую папку. Это расчёт при полном растворении, не эксперимент. Кальциевая соль исключена из конструктора: требуется определить основу концентрации. Для передаваемого результата добавьте ссылку на исходный паспорт T07 урока 2.1 и модель. HTML моделирует операции JavaScript, а не запускает Python.

[Типы Python](https://docs.python.org/3.12/library/stdtypes.html), [структуры данных](https://docs.python.org/3.12/tutorial/datastructures.html), [JSON](https://docs.python.org/3.12/library/json.html), [копирование](https://docs.python.org/3.12/library/copy.html).
