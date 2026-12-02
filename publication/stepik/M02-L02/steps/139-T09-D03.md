# Как извлечь заголовки и экспериментальные строки?

Заголовки содержат вложенные элементы индексов, степеней и курсива. cell.text может не вернуть полный текст; itertext даёт текст элемента и потомков, join объединяет, strip убирает внешние пробелы.

```python
headers = []
for cell in table_wrap.findall("./table/thead/tr")[-1].findall("th"):
    text = "".join(cell.itertext()).strip()
    headers.append(text)
print(headers)

xml_rows = []
for tr in table_wrap.findall("./table/tbody/tr"):
    values = []
    for td in tr.findall("td"):
        value = "".join(td.itertext()).strip()
        values.append(value)
    xml_rows.append(values)
print(len(xml_rows))
print(xml_rows[0])
```

Ожидаются 20 строк, первый ряд: ['65','35','1','2.851','6.982','1.183','1.122','1.132','1.102','1.102']. Значения пока строки. Последняя строка thead соответствует десяти полям именно этой таблицы; другие структуры требуют отдельной обработки объединённых ячеек. В тренажёре извлеките по одной ячейке и сопоставьте её заголовок. Не теряйте единицы и смысл при переименовании.

| XML | CSV |
|---|---|
| x1 (%) | acetonitrile_percent |
| x2 (°C) | column_temperature_C |
| x3 (mL min−1) | flow_mL_min |
| Rt p-ATO | retention_p_ATO_min |
| Rt ATO-l | retention_ATO_lactone_min |
| Sym p-ATO | symmetry_p_ATO |
| Sym o-ATO | symmetry_o_ATO |
| Sym ATO | symmetry_ATO |
| Sym ATO-l | symmetry_ATO_lactone |
| RRt p-ATO | relative_retention_p_ATO |
