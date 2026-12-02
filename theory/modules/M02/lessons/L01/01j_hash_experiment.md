# Контроль целостности научных данных

Достаточно профиля base. Выполняйте ячейки последовательно из корня курса.

## 1. Контрольный пример

~~~python
import hashlib
raw = b"abc"
digest = hashlib.sha256(raw)
print(digest.hexdigest())
~~~

import подключает модуль; b"abc" создаёт bytes; присваивание сохраняет вход; sha256 создаёт объект хеширования; hexdigest возвращает HEX-строку; print выводит. Эталон: ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad. digest() возвращает 32 байта, hexdigest() — 64 символа.

## 2. Реальный файл

~~~python
from pathlib import Path
import hashlib
import json
path = Path("practicuum/shared/data/compounds.json")
raw = path.read_bytes()
reference_hash = hashlib.sha256(raw).hexdigest()
print(len(raw))
print(reference_hash)
print(len(reference_hash))
~~~

Path формирует путь; read_bytes читает без декодирования; sha256 и hexdigest вычисляют отпечаток; len(raw) — размер, len(reference_hash) — 64. Размер и хеш получите фактически. Если файл не найден, диагностируйте путь по T02. json нужен для последующего разбора.

## 3. Отдельный каталог опыта

~~~python
import tempfile
work = Path("practicuum/workspace/my_research")
work.mkdir(parents=True, exist_ok=True)
out = Path(tempfile.mkdtemp(prefix="T06_", dir=work))
print(out)
~~~

tempfile — стандартный модуль; mkdir создаёт каталог; parents=True создаёт отсутствующих родителей; exist_ok=True допускает существующий каталог; mkdtemp создаёт новый уникальный каталог внутри work, prefix задаёт начало имени; Path преобразует строку пути в объект; print показывает путь. Каталог не удаляется автоматически. Каждый запуск сохраняет отдельные копии.

## 4. Точная копия и пробел

~~~python
exact = out / "compounds_exact.json"
spaced = out / "compounds_with_space.json"
exact.write_bytes(raw)
spaced.write_bytes(raw + b" ")
~~~

Оператор / присоединяет имя файла; write_bytes записывает байты; raw + b" " добавляет один байт пробела. Исходник не записываем. До сравнения предскажите: совпадут ли хеш точной копии, хеш копии с пробелом, увеличится ли её размер на один, останутся ли равными разобранные объекты?

~~~python
original_records = json.loads(raw.decode("utf-8"))
for candidate in [exact, spaced]:
    payload = candidate.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    records = json.loads(payload.decode("utf-8"))
    print(candidate.name)
    print(len(payload))
    print(payload == raw)
    print(digest == reference_hash)
    print(records == original_records)
~~~

decode преобразует байты в текст; loads разбирает JSON; список [exact, spaced] содержит два пути; for перебирает их; read_bytes читает копию; sha256/hexdigest вычисляют хеш; candidate.name — имя файла; len — размер; == сравнивает байты, хеши и объекты; print выводит каждую проверку. Ожидается:

| Файл | Размер | Байты равны | Хеш равен | Объект равен |
|---|---|---|---|---|
| Точная копия | N | True | True | True |
| Пробел | N+1 | False | False (ожидается) | True |

## 5. Намеренно изменяем значение только в копии

~~~python
changed_records = json.loads(raw.decode("utf-8"))
print(changed_records[0]["cid"])
~~~

Проверьте, что первая запись имеет CID 5311037 (истрадефиллин). Если порядок изменился, остановитесь и найдите запись по CID, как в T05. Не изменяйте иной объект.

~~~python
changed_records[0]["molecular_weight_g_mol"] = 400.0
changed = out / "compounds_modified.json"
changed_text = json.dumps(changed_records, ensure_ascii=False, indent=2)
changed.write_bytes(changed_text.encode("utf-8"))
~~~

Индекс 0 и ключ выбирают поле, присваивание заменяет его значением 400.0, введённым исключительно для учебной порчи копии. json.dumps сериализует объект, ensure_ascii=False сохраняет Unicode без обязательного экранирования, indent=2 задаёт отступы; encode переводит текст в UTF-8, write_bytes записывает копию. Сериализация может изменить также форматирование.

~~~python
payload = changed.read_bytes()
print(payload == raw)
print(hashlib.sha256(payload).hexdigest() == reference_hash)
print(json.loads(payload.decode("utf-8")) == original_records)
~~~

Читаем копию и сравниваем байты, отпечаток и разобранный объект. Ожидается False, False, False.

При условной молярной концентрации C=1 ммоль/л, массовая концентрация c_m=C*M/1000 в г/л. Исходная запись M=384.4 даёт 0.3844 г/л; изменённая M=400.0 даёт 0.4000 г/л, относительное отличие около +4.06%. Это пересчёт заданной концентрации, не прогноз растворимости.

## 6. Проверяем сохранность источника

~~~python
source_after = path.read_bytes()
print(source_after == raw)
assert source_after == raw
~~~

Повторно читаем источник; == сравнивает с исходным снимком; assert при ложном условии обычно вызывает AssertionError. При оптимизации assert может отключаться, обязательные производственные проверки реализуют явным условием и исключением.

## 7. Реализация в курсе

~~~python
def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
~~~

def объявляет функцию; path — параметр; Path/read_bytes читают вход; sha256/hexdigest вычисляют хеш; return возвращает значение. Закреплённый ESOL_SHA из course_support.py:
~~~text
8c06a76f0c6487d29ab0f903e6a7a7139f189ab3c1178f159c8be8964602f189
~~~
Это эталон из кода, не заново измеренный локальный хеш. esol() при несовпадении вызывает ValueError. Не меняйте эталон для прохождения теста.

Решение: при совпадении с доверенным хешем продолжить структурную и научную проверки; при несовпадении остановить расчёт с закреплённым входом, определить причину, проверить происхождение и зафиксировать решение. Далее оформим паспорта.
