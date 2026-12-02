# Словари — как хранить свойства молекулы?

~~~python
compound = {
    "name": "caffeine",
    "cid": 2519,
    "formula": "C8H10N4O2",
    "molecular_weight_g_mol": 194.19
}
molar_mass = compound["molecular_weight_g_mol"]
print(molar_mass)
~~~

dict связывает уникальные ключи со значениями. Обращение по ключу даёт 194.19 без запоминания позиции. В тренажёре исследуйте поля карточки кофеина, включая XLogP и TPSA. Отсутствующий ключ purity вызывает KeyError при обращении в скобках; compound.get("purity") возвращает None по умолчанию. Это не подтверждает чистоту реагента.

## Отсутствующее значение и ноль

~~~python
compound = {
    "name": "atorvastatin_calcium",
    "cid": 60822,
    "molecular_weight_g_mol": 1155.3,
    "pubchem_XLogP": None
}
print("pubchem_XLogP" in compound)
print("purity" in compound)
~~~

True, False. None соответствует null в исходном JSON; ключ присутствует, числовое значение отсутствует. Отсутствующий ключ — другая ситуация. Для сравнения, в закреплённой карточке теофиллина XLogP=0 — конкретное число. Не превращайте неизвестное в ноль или чистоту 100%. in для словаря проверяет ключ.

## Изменяемость и копирование

~~~python
original = {"cid": 5311037, "molecular_weight_g_mol": 384.4}
working = original
working["molecular_weight_g_mol"] = 400.0
print(original)
~~~

Оба имени ссылаются на один объект. original теперь содержит 400.0. Это контролируемое изменение в памяти, не обновление источника.

~~~python
original = {"cid": 5311037, "molecular_weight_g_mol": 384.4}
working = original.copy()
working["molecular_weight_g_mol"] = 400.0
print(original)
print(working)
~~~

Теперь исходный словарь сохраняет 384.4. copy создаёт поверхностную копию: вложенные изменяемые объекты могут остаться общими. Для плоских карточек с числами и строками этого достаточно. В тренажёре сравните оба режима.
