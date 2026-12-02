# Как визуализировать научные результаты?

Кофеин 0,514960 и истрадефиллин 0,260146 ммоль/л при одинаковых 1 мг и 10 мл; отношение ≈1,98, объясняется обратной пропорциональностью M при фиксированных m,V. Если условия разные, такое объяснение недостаточно.

| Тип | Задача |
|---|---|
| Столбчатая диаграмма | Сравнение отдельных категорий |
| Линейный график | Изменение результата при изменении параметра |
| Диаграмма рассеяния | Связь наблюдаемого и прогнозируемого |
| Гистограмма | Распределение по интервалам |

```python
import matplotlib.pyplot as plt
fig_demo, ax = plt.subplots(figsize=(6,4))
ax.bar(["Кофеин","Истрадефиллин"], [0.5149595756733096,0.2601456815816858])
ax.set_ylabel("Концентрация, ммоль/л")
ax.set_ylim(bottom=0)
plt.show()
```

pyplot импортируется под именем plt; subplots создаёт фигуру и оси; figsize — дюймы; bar строит столбцы; set_ylabel подписывает ось; set_ylim задаёт пределы. В тренажёре сравните ось от нуля и обрезанную ось. Столбчатая диаграмма начинается с нуля, иначе отношение высот искажает сравнение; для линейного графика это не универсальное правило.

Не вводите повторно результаты вручную, используйте отчёт:

```python
valid = [r for r in normalized_reports if r["status"] == "CALCULATED"]
labels = []
values = []
for report in valid:
    inp = report["input"]
    labels.append(f'{report["batch_pos"]} / CID {inp["cid"]}')
    concentration_mmol_L = report["concentration_mol_L"] * 1000
    if not math.isfinite(concentration_mmol_L):
        raise ValueError("PLOT_UNIT_OVERFLOW")
    values.append(concentration_mmol_L)
if not valid:
    raise ValueError("NO_CALCULATED_ROWS")
fig_comparison, ax = plt.subplots(figsize=(7, 4))
ax.bar(labels, values)
ax.set_ylabel("Концентрация, ммоль/л")
ax.set_xlabel("Позиция / CID")
ax.set_title(f"Расчётные записи: {len(valid)} из {len(normalized_reports)}")
ax.set_ylim(bottom=0)
fig_comparison.tight_layout()
fig_comparison.savefig(OUT / "concentrations.png", dpi=150, bbox_inches="tight")
fig_comparison.savefig(OUT / "concentrations.svg", bbox_inches="tight")
plt.show()
```

Позиция/CID различают расчёты одного вещества. Перевод в ммоль/л проверяется на переполнение. Отказы не получают нулевые концентрации и остаются в журнале. Если нет рассчитанных строк, график отсутствует и экспорт не объявляется завершённым по этой схеме. Для отчёта без рассчитанных строк согласуйте альтернативный пакет со статусами.

Отдельная задача: зависимость c(m) при постоянных M,V; наклон 1000/(M V_ml) в (ммоль/л)/мг. В тренажёре измените вещество и объём. Линия продолжена до нуля только для иллюстрации модели, контракт требует положительную массу.

```python
masses = list(range(1, 11))
concentrations = [concentration(mass, 194.19, 10) * 1000 for mass in masses]
fig_mass_series, ax = plt.subplots(figsize=(6, 4))
ax.plot(masses, concentrations, marker="o")
ax.set_xlabel("Масса, мг")
ax.set_ylabel("Концентрация, ммоль/л")
ax.grid(True, alpha=0.3)
plt.show()
```

plot строит линию по координатам, marker="o" отмечает точки, grid добавляет сетку, alpha задаёт прозрачность. Отдельные имена фигур предотвращают сохранение не той диаграммы. savefig сохраняет PNG с dpi=150 и SVG, bbox_inches="tight" уменьшает поля. Основная диаграмма сохранена до show. На графиках явно указывайте единицы и расчётный характер результата.
