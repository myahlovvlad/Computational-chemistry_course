# Предпосылки и среда
M01–M02: исследовательский вопрос, Python, файлы, JSON, SHA256, воспроизводимость; M03-L01: графы, SMILES, стереометки, identity_passport.json. Новое окружение для этого урока: Python 3.12, отдельная venv, RDKit 2025.9.4 (версия rdBase 2025.09.4). Не заменять глобальный профиль курса. Из корня распакованного learner:
```text
python -m venv .venv-m03l02
```
Windows: .venv-m03l02\Scripts\python.exe -m pip install -r publication/stepik/M03-L02/requirements-publication.txt
Linux/macOS: .venv-m03l02/bin/python -m pip install -r publication/stepik/M03-L02/requirements-publication.txt
Затем тем же интерпретатором запустите python -m jupyterlab из корня. Интернет нужен для установки пакетов, не для HTML и сохранённых исходников. Избегайте смешивания ядер; проверьте rdBase.rdkitVersion. Если identity_passport отсутствует, вернитесь к M03-L01; не выдавайте новый документ за старый. Источник и права: SOURCE-LEDGER.md. Не нужно устанавливать вычислительные пакеты всего курса.
