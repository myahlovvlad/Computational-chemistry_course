import numpy as np
from scipy.optimize import least_squares
from T03_speciation import speciation


def log_solubility(pH, pKa, logS0, kind='acid'):
    pH, pKa, logS0 = (np.asarray(x, dtype=float) for x in (pH, pKa, logS0))
    if not all(np.all(np.isfinite(x)) for x in (pH, pKa, logS0)):
        raise ValueError('Некорректные параметры')
    if kind not in ('acid', 'base'):
        raise ValueError('Допустимы acid или base')
    d = pH - pKa if kind == 'acid' else pKa - pH
    return logS0 + np.logaddexp(0, np.log(10)*d)/np.log(10)


def equilibrium_state(pH, pKa, S0, available, kind='acid'):
    if not np.isfinite(S0) or S0 <= 0 or not np.isfinite(available) or available < 0:
        raise ValueError('Некорректные S0 или запас')
    logS = log_solubility(pH, pKa, np.log10(S0), kind)
    f = speciation(pH, pKa, kind)
    total = np.zeros_like(logS) if available == 0 else np.minimum(available, 10**np.minimum(logS, np.log10(available)))
    return dict(logS=logS, total=total, neutral=total*f['neutral'], ionized=total*f['ionized'], solid=np.maximum(0, available-total))


def fit_parameters(pH, S, kind='acid'):
    pH, S = (np.asarray(x, dtype=float) for x in (pH, S))
    if pH.ndim != 1 or S.shape != pH.shape or len(np.unique(pH)) < 3 or not np.all(np.isfinite(pH)) or not np.all(np.isfinite(S)&(S>0)):
        raise ValueError('Некорректные данные')
    observed = np.log10(S)
    def residuals(theta):
        return log_solubility(pH, theta[1], theta[0], kind)-observed
    fits = [least_squares(residuals, [observed.min(), p], bounds=([-np.inf,-5],[np.inf,20]), gtol=1e-13, ftol=1e-13, xtol=1e-13) for p in (0,5,10,15)]
    fit = min((f for f in fits if f.success), key=lambda f: f.cost)
    return dict(logS0=float(fit.x[0]), pKa=float(fit.x[1]), RMSE_log=float(np.sqrt(np.mean(fit.fun**2))), residuals=fit.fun.tolist(), condition=float(np.linalg.cond(fit.jac)), boundary=bool(min(abs(fit.x[1]+5),abs(fit.x[1]-20))<.01))
