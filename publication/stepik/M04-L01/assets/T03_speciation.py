import numpy as np

def speciation(pH, pKa, kind='acid'):
    pH = np.asarray(pH, dtype=float)
    pKa = np.asarray(pKa, dtype=float)
    if not np.all(np.isfinite(pH)) or not np.all(np.isfinite(pKa)):
        raise ValueError('Некорректные pH или pKa')
    if kind not in ('acid', 'base'):
        raise ValueError('Допустимы acid или base')
    with np.errstate(over='ignore', under='ignore'):
        d = np.log(10.0) * (pH - pKa)
        protonated = np.exp(-np.logaddexp(0.0, d))
        deprotonated = np.exp(-np.logaddexp(0.0, -d))
    neutral, ionized = (protonated, deprotonated) if kind == 'acid' else (deprotonated, protonated)
    return {'neutral': neutral, 'ionized': ionized}

def target_ph(pKa, fraction, kind='acid'):
    if not np.isfinite(pKa) or not 0 < fraction < 1 or kind not in ('acid', 'base'):
        raise ValueError('Некорректные параметры')
    return pKa + (1 if kind == 'acid' else -1) * np.log10((1-fraction)/fraction)

def absorbance(pH, pKa, total_um, eps_n, eps_i, path_cm=1):
    if not all(np.isfinite(x) and x >= 0 for x in (total_um, eps_n, eps_i, path_cm)):
        raise ValueError('Некорректные параметры')
    f = speciation(pH, pKa)
    return path_cm * total_um * 1e-6 * (eps_n*f['neutral'] + eps_i*f['ionized'])
