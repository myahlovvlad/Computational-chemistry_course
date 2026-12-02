# Чтение реальных научных данных

Достаточно профиля base. Используем стандартную библиотеку Python. Выполняйте блоки последовательно. Для самостоятельного Notebook откройте курс в Jupyter/VS Code, установите рабочий каталог ядра в корень репозитория (проверьте Path.cwd()). В исходной тетради практикума уже предусмотрена настройка импорта course_support; отдельно повторять её не нужно.

## 1. Найти файл

~~~python
from pathlib import Path
print(Path.cwd())
DATA = Path("practicuum/shared/data")
path = DATA / "compounds.json"
print(path)
print(path.is_file())
~~~

from pathlib import Path подключает класс файлового пути; Path.cwd() показывает рабочий каталог процесса; Path(...) создаёт относительный путь; оператор / присоединяет компонент пути, не делит числа; is_file() проверяет наличие обычного файла; print выводит результат. Ожидается True. Если False, остановитесь, вернитесь к T02 и исправьте рабочий каталог. В подготовленном Notebook курса можно использовать from course_support import DATA после его штатной начальной ячейки; DATA указывает на каталог исходников.

## 2. Байты

~~~python
raw = path.read_bytes()
print(type(raw))
print(len(raw))
~~~

read_bytes() читает байты без декодирования; raw сохраняет результат; type показывает тип bytes; len — число байтов. Фактический размер измерьте самостоятельно: он зависит от версии и переводов строк.

## 3. Декодирование

~~~python
text = raw.decode("utf-8")
print(type(text))
print(text[:100])
~~~

decode преобразует байты в текст; type показывает str; [:100] выбирает первые 100 кодовых точек (или меньше для короткой строки); print выводит. Текст ещё не является разобранным JSON.

## 4. Разбор

~~~python
import json
records = json.loads(text)
print(type(records))
print(len(records))
~~~

import json подключает стандартный модуль; loads разбирает текст; type и len показывают тип list и 7 элементов в текущем наборе. Это не доказательство семи уникальных веществ.

~~~python
record = records[0]
print(record["name"])
print(record["cid"])
print(record["formula"])
print(record["molecular_weight_g_mol"])
~~~

Индекс 0 выбирает первую запись; квадратные скобки со строковым ключом извлекают поле словаря; print выводит. Ожидается istradefylline, 5311037, C20H24N4O4, 384.4. Порядок записей может меняться; для выбора объекта лучше использовать идентификатор.

~~~python
for record in records:
    if record["cid"] == 60823:
        print(record["name"])
        print(record["formula"])
        print(record["molecular_weight_g_mol"])
~~~

for перебирает записи; if проверяет условие; == сравнивает значения (не присваивает); отступы задают вложенные блоки; print выводит поля только при совпадении. Ожидается atorvastatin, C33H35FN2O5, 558.6. Это демонстрация поиска; в дальнейшем проверим отсутствие и множественность совпадений. Циклы и условия подробно в L02.

## 5. Чтение CSV

~~~python
import csv
path = DATA / "esol.csv"
with path.open("r", encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
print(len(rows))
~~~

import csv подключает модуль; path задаёт файл; open открывает в режиме r (чтение); encoding указывает UTF-8; newline="" оставляет обработку переводов строк CSV-парсеру; with закрывает файл по выходе из блока; as stream связывает имя с открытым потоком; DictReader использует заголовки как ключи; list собирает записи, len считает их. Ожидается 1128. Число записей не подтверждает идентичность файла.

~~~python
row = rows[0]
print(row["Compound ID"])
print(row["measured log solubility in mols per litre"])
print(row["ESOL predicted log solubility in mols per litre"])
value = row["measured log solubility in mols per litre"]
print(type(value))
~~~

Выбираем первую запись; извлекаем поля; сохраняем наблюдение в value, проверяем тип. Вывод Amigdalin, -0.77, -0.9740000000000001, <class 'str'>. DictReader по умолчанию возвращает обычные значения как строки.

~~~python
observed = float(row["measured log solubility in mols per litre"])
predicted = float(row["ESOL predicted log solubility in mols per litre"])
error = predicted - observed
print(round(error, 3))
~~~

float преобразует допустимый текст числа; присваивания сохраняют наблюдение и прогноз; вычитание даёт остаток прогноз − наблюдение; round округляет для вывода, print выводит −0.204. Прогноз занижает logS на 0,204. Не округляйте промежуточные значения без обоснования. Для полного набора нужны также проверки пропусков, конечности чисел, структуры и версии; штатная функция esol() проверяет SHA-256 и число записей перед преобразованием.

## 6. Разное представление, равное содержание

~~~python
a = '{"name":"caffeine","cid":2519}'
b = '{\n  "name": "caffeine",\n  "cid": 2519\n}'
print(a.encode("utf-8") == b.encode("utf-8"))
print(json.loads(a) == json.loads(b))
~~~

a и b — строки; \n представляет перевод строки LF; encode преобразует в байты, loads — в объекты; == проверяет равенство; print выводит False и True. Пробелы вне строковых значений здесь не меняют разобранный объект. Это не универсальная проверка научной эквивалентности.

## 7. Диагностика

| Ошибка | Что проверить |
|---|---|
| FileNotFoundError | Путь и рабочий каталог |
| UnicodeDecodeError | Кодировку и происхождение |
| JSONDecodeError | Синтаксис и полноту документа |
| KeyError | Имена полей |
| ValueError | Формат числа и пропуски |
| TypeError | Совместимость типов |
| Логическая ошибка | CID, химическую форму, единицы, определение величины |

Техническая проверка: файл открывается, декодируется и разбирается. Структурная: ожидаемые поля, типы, число записей, пропуски. Научная: объект, форма, величина, единицы и происхождение. В T06 проверим идентичность байтов.
