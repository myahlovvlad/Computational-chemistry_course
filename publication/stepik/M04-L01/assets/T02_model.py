"""Учебная модель одной растворённой формы."""
from math import log, exp, isfinite
R = 8.314462618

def delta_mu(ratio, temperature):
    if not all(isfinite(x) and x > 0 for x in (ratio, temperature)):
        raise ValueError("Отношение и температура должны быть положительными и конечными")
    return R * temperature * log(ratio) / 1000

def dissolution(t, cs, k, mass, volume):
    if not all(isfinite(x) and x > 0 for x in (cs, k, volume)):
        raise ValueError("Некорректные параметры")
    if not all(isfinite(x) and x >= 0 for x in (t, mass)):
        raise ValueError("Некорректное время или масса")
    return min(cs * (1 - exp(-k*t)), mass / volume)
