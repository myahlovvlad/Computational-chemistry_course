import numpy as np
from scipy.special import logsumexp
from scipy.optimize import brentq, least_squares


def log_fractions(pH, pKas):
    pH, pKas = np.asarray(pH, float), np.asarray(pKas, float)
    if pKas.ndim != 1 or not pKas.size or not np.all(np.isfinite(pKas)) or not np.all(np.isfinite(pH)):
        raise ValueError('Некорректные pH или pKa')
    j = np.arange(pKas.size + 1)
    cumulative = np.r_[0., np.cumsum(pKas)]
    w = np.log(10.) * (pH[..., None] * j - cumulative)
    return w - logsumexp(w, axis=-1, keepdims=True)


def polyprotic_speciation(pH, pKas):
    return np.exp(log_fractions(pH, pKas))


def mean_charge(pH, pKas, z0):
    if not np.isfinite(z0) or z0 != int(z0):
        raise ValueError('z0 должен быть целым')
    f = polyprotic_speciation(pH, pKas)
    return np.sum(f * (z0 - np.arange(f.shape[-1])), axis=-1)


def isoelectric_point(pKas, z0, lower=-5., upper=20.):
    if not np.isfinite(lower) or not np.isfinite(upper) or lower >= upper:
        raise ValueError('Некорректный интервал')
    def objective(p):
        return float(mean_charge(p, pKas, z0))
    if not objective(lower) > 0 or not objective(upper) < 0:
        raise ValueError('Нет подтверждённой смены знака')
    return brentq(objective, lower, upper)


def log_solubility_poly(pH, pKas, logS_ref, ref_index):
    logs = log_fractions(pH, pKas)
    if not isinstance(ref_index, (int, np.integer)) or not 0 <= ref_index < logs.shape[-1] or not np.isfinite(logS_ref):
        raise ValueError('Некорректная опорная форма или растворимость')
    return logS_ref - logs[..., ref_index]/np.log(10.)


def equilibrium_state(pH, pKas, S0, stock, ref_index=1):
    if not np.isfinite(S0) or S0 <= 0 or not np.isfinite(stock) or stock < 0:
        raise ValueError('Некорректные S0 или запас')
    l = log_solubility_poly(pH, pKas, np.log10(S0), ref_index)
    c = np.zeros_like(l) if stock == 0 else np.minimum(stock, 10**np.minimum(l, np.log10(stock)))
    return dict(logS=l, total=c, forms=c[..., None]*polyprotic_speciation(pH, pKas), solid=np.maximum(0, stock-c))


def fit_ampholyte(pH, S):
    pH, S = np.asarray(pH, float), np.asarray(S, float)
    if pH.ndim != 1 or pH.shape != S.shape or np.unique(pH).size < 4 or not np.all(np.isfinite(pH)) or not np.all(np.isfinite(S)&(S>0)):
        raise ValueError('Некорректные данные')
    obs = np.log10(S)
    def residuals(theta):
        l, p1, delta = theta
        return log_solubility_poly(pH, [p1,p1+delta], l, 1)-obs
    fits = [least_squares(residuals, [obs.min(),p,d], bounds=([-np.inf,-5,0],[np.inf,20,25]), gtol=1e-12, ftol=1e-12, xtol=1e-12) for p,d in [(2,6),(4,4),(1,10)]]
    valid = [f for f in fits if f.success]
    if not valid:
        raise RuntimeError('Оптимизация не сошлась')
    f = min(valid, key=lambda r:r.cost)
    l,p,d = f.x
    return dict(S0=float(10**l), pKa1=float(p), pKa2=float(p+d), RMSE_log=float(np.sqrt(np.mean(f.fun**2))), condition=float(np.linalg.cond(f.jac)), residuals=f.fun.tolist(), active_bounds=f.active_mask.tolist())


def microconstants(K1, K2, fraction):
    if not all(np.isfinite(x) and x > 0 for x in (K1,K2,fraction)) or fraction >= 1:
        raise ValueError('Некорректные микроконстанты')
    return fraction*K1, (1-fraction)*K1, K2/fraction, K2/(1-fraction)
