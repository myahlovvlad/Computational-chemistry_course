# Как программа работает с файлами?

```python
from pathlib import Path
path = Path("reports.json")
print(path.name)
print(path.stem)
print(path.suffix)
```

reports.json, reports, .json. Path представляет путь; exists проверяет наличие, is_file — файл, read_text читает, write_text записывает текст.

Используйте настройку ROOT и импорт workspace из разбора A:

```python
OUT = workspace("M02-L02", "case") / "T07-run-001"
OUT.mkdir(parents=True, exist_ok=False)
```

Оператор / объединяет компоненты пути; parents=True создаёт родителей; exist_ok=False не позволяет незаметно повторить имя запуска. При повторном исполнении выберите новый run_id. Стандартное расположение: practicuum/workspace/M02-L02/case/T07-run-001/ (фактический путь задаёт workspace). Содержимое: reports.json, reports.csv, concentrations.png, concentrations.svg, manifest.json. Не смешивайте разные запуски. Режимы записи ниже могут перезаписать файлы внутри уже созданной папки, поэтому не используйте её для другого исследования.
