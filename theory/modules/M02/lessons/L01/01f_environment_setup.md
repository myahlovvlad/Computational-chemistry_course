# Настройка рабочей среды

## 1. Проверка Python

Требуется Python 3.12 x64 и доступ к источникам пакетов при первой установке. Windows: официальный источник https://www.python.org/downloads/windows/ ; Linux/WSL: подходящий пакет своего дистрибутива. В PowerShell:

~~~powershell
python --version
Get-Command python
~~~

В Bash:

~~~bash
python3 --version
command -v python3
~~~

--version выводит версию; Get-Command и command -v показывают, как оболочка находит команду. Ожидается Python 3.12.x. В Ubuntu 24.04, если отсутствуют Python или venv:

~~~bash
sudo apt update
sudo apt install python3.12 python3.12-venv
~~~

sudo запускает административную команду, apt update обновляет сведения о пакетах, apt install устанавливает перечисленные пакеты. Не заменяйте системный Python вручную. В Windows после установки откройте новый терминал. Если bootstrap-команда python3 указывает на другую версию, проверьте её перед запуском курса.

## 2. Как устроен venv?

Учебный пример, выполнять для курса не нужно: python -m venv example_env (в Bash python3 -m venv example_env). Python запускает интерпретатор, -m выполняет модуль, venv создаёт окружение, example_env — его каталог. Внутри находятся Scripts/ или bin/, Lib/ или lib/, pyvenv.cfg.

## 3. Установка base

Из корня уже загруженного доверенного репозитория, Windows PowerShell:

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Profile base
~~~

powershell запускает отдельный процесс Windows PowerShell; -NoProfile не загружает профиль оболочки; -ExecutionPolicy Bypass действует на этот процесс, не меняет постоянную политику и допустим только для доверенного сценария; -File задаёт файл; scripts/setup-windows.ps1 — установщик; -Profile base — выбор профиля.

Linux/WSL:

~~~bash
bash scripts/setup-linux.sh base
~~~

bash запускает оболочку; scripts/setup-linux.sh — путь к сценарию; base — аргумент профиля.

Установщик проверяет uv; при отсутствии создаёт локальный bootstrap и устанавливает uv==0.13.8; при наличии использует найденный uv. Выбирает каталог окружения, синхронизирует зависимости, регистрирует course-v2-base и выводит путь, профиль, ядро и версию uv.

Для понимания (не выполнять вместо установщика):

~~~bash
uv sync --frozen --project scripts/environment --python 3.12 --no-default-groups
~~~

uv sync синхронизирует окружение; --frozen использует lock-файл без обновления и проверки актуальности относительно требований; --project задаёт каталог проекта; --python 3.12 — линию Python; --no-default-groups исключает группы по умолчанию. chem добавляет --group chem. Установщик задаёт UV_PROJECT_ENVIRONMENT для отдельного каталога.

Условный вывод, не фактическое свидетельство установки:

~~~json
{"profile":"base","environment":".../scripts/environment/.venv-base","kernel":"course-v2-base","uv":"uv 0.13.8"}
~~~

## 4. JupyterLab и VS Code

Из корня, Windows:

~~~powershell
./scripts/environment/.venv-base/Scripts/python.exe -m jupyterlab
~~~

Linux:

~~~bash
scripts/environment/.venv-base/bin/python -m jupyterlab
~~~

Путь задаёт конкретный интерпретатор; -m запускает модуль jupyterlab. Используйте фактический каталог из сообщения установщика; при общем checkout возможны .venv-linux-base и .venv-windows-base. При переносе репозитория повторите регистрацию установщиком.

В VS Code откройте File → Open Folder → корень проекта; установите расширения Python и Jupyter от Microsoft; Ctrl+Shift+P → Python: Select Interpreter → фактический Python base. Откройте Notebook, Select Kernel → «Курс химии v2 · base · uv». Выбор .py-интерпретатора не заменяет выбор ядра.

## 5. Проверка интерпретатора и библиотек

~~~python
import sys
import matplotlib

print(sys.executable)
print(sys.version)
print(matplotlib.__version__)
~~~

import sys подключает сведения об интерпретаторе; import matplotlib проверяет импорт библиотеки; print(sys.executable) выводит путь, print(sys.version) — версию Python, print(matplotlib.__version__) — версию импортированного Matplotlib. Ожидается 3.12.x и 3.11.2 согласно текущему pyproject.toml.

## 6. Контрольный расчёт

~~~python
e1 = 1
e2 = -1
e3 = 0
e4 = 2
bias = (e1 + e2 + e3 + e4) / 4
mae = (abs(e1) + abs(e2) + abs(e3) + abs(e4)) / 4
mse = (e1**2 + e2**2 + e3**2 + e4**2) / 4
rmse = mse**0.5
print(bias)
print(mae)
print(rmse)
~~~

Четыре присваивания задают остатки. bias — среднее со знаком, abs — модуль, mae — среднее модулей, **2 — квадрат, mse — среднее квадратов, **0.5 — корень, print — вывод. Эталон 0.5, 1.0, 1.224744871391589. Перезапустите ядро и выполните всё.

## 7. Диагностика

| Симптом | Проверка |
|---|---|
| python не найден | Установка, разрешение команды |
| ModuleNotFoundError | sys.executable, профиль и ядро |
| Несовместимая версия | python --version / python3 --version |
| Ошибка venv | Наличие компонента venv |
| Ошибка загрузки | Сеть, источник, платформа, фактический лог |
| Kernel died | Журнал, путь и конфигурация ядра |
| RDKit недоступен в base | Для химической задачи требуется chem |

Не запускайте произвольный pip install при каждой ошибке. Сначала выясните, какое окружение используется и требуется ли пакет в нём. Инструкции основаны на scripts/README.md, setup-windows.ps1, setup-linux.sh, setup_environment.py и pyproject.toml. При изменении версий сверяйтесь с текущим checkout.
