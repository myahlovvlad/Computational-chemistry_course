# Как в XML представлена статья?

XML — дерево элементов с вложениями и атрибутами. article — статья, sec — раздел, table-wrap — контейнер таблицы, label — обозначение, table — таблица, thead — заголовки, tbody — данные, tr — строка, th — заголовочная ячейка, td — ячейка данных. Упрощённая схема: article → … → table-wrap → table → tbody → tr → td. Атрибут id позволяет найти конкретную таблицу.

```python
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "programm/course.json").is_file())
DATA = ROOT / "practicuum/shared/data"
xml_path = DATA / "source-responses/hplc_article.xml"
tree = ET.parse(xml_path)
root = tree.getroot()
print(root.tag)

table_id = "molecules-18-02469-t001"
table_wrap = root.find(f".//table-wrap[@id='{table_id}']")
if table_wrap is None:
    raise ValueError("TABLE_NOT_FOUND")
print(table_wrap.findtext("label"))
```

ET.parse строит дерево, getroot возвращает корень, tag — имя элемента, find ищет по пути, .// — поиск среди потомков, условие в скобках — атрибут. Ожидаются article и Table 1. Не выбирайте первую случайную таблицу. Пример работает с закреплённым XML; для недоверенных файлов нужны защитные меры парсинга.
