# Подготовка к самостоятельному исследованию

Откройте собственную копию practicuum/modules/M02/lessons/L02/Notebooks_labs/02_lab.ipynb. Не изменяйте исходный шаблон. Выполните исходную ячейку настройки:

```python
from pathlib import Path
import sys
import json
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / 'programm/course.json').is_file())
sys.path.insert(0, str(ROOT / 'practicuum/shared'))
from course_support import compound, workspace, write_json, init_dossier
OUT = workspace('M02-L02', 'lab')
DOSSIER = init_dossier()
```

Path.cwd() — текущий каталог; parents — родители; next — первый подходящий элемент; sys.path.insert — путь поиска модулей; compound — закреплённая карточка; workspace — рабочая папка; init_dossier — инициализация досье; write_json — служебная запись JSON. При отсутствии корня курса проверьте рабочий каталог. Допустимо повторно использовать собственные функции T05–T07, если вы можете объяснить их назначение, проверить контракт и адаптировать к новой задаче. Самостоятельность не требует переписывать всё с нуля. Не открывайте преподавательские решения до сдачи.
