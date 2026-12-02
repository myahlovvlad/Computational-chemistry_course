# Воспроизводим разобранный пример A

```python
positions = [1, 2]
comparison = []
for position in positions:
    xml_row = xml_rows[position - 1]
    csv_row = csv_rows[position - 1]
    if len(xml_row) != len(headers):
        raise ValueError("XML_ROW_WIDTH")
    if None in csv_row or any(csv_row[field] is None for field in csv_headers):
        raise ValueError("CSV_ROW_WIDTH")
    for index, xml_header in enumerate(headers):
        csv_field = column_mapping[xml_header]
        source_text = xml_row[index]
        target_text = csv_row[csv_field]
        equal = parse_number(source_text) == parse_number(target_text)
        comparison.append({
            "position": position, "xml_header": xml_header,
            "csv_field": csv_field, "xml_value": source_text,
            "csv_value": target_text, "match": equal
        })
differences = [row for row in comparison if not row["match"]]
print("Проверено:", len(comparison))
print("Расхождений:", len(differences))
```

Ожидается 20 сравнений, 0 расхождений. Это вывод только о проверенных ячейках. Добавьте третью строку с другим режимом самостоятельно. Отчёт хранит позицию, исходный заголовок, поле CSV, исходный и перенесённый текст, результат.

```python
t1 = parse_number(xml_rows[0][3])
t2 = parse_number(xml_rows[1][3])
delta_min = t2 - t1
delta_seconds = delta_min * Decimal("60")
print(delta_min)
print(delta_seconds)
```

0.005; 0.300. Это вычисление по опубликованным наблюдениям, не новое измерение. При ошибочном или отсутствующем числе сохраняйте исходный текст и причину отказа; не объявляйте прерванную проверку завершённой.
