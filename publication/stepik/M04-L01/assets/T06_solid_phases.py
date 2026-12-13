import numpy as np
from scipy.optimize import least_squares
from T04_solubility import log_solubility
R = 8.314462618

def log_polymorph_ratio(dg, T):
    dg, T = np.asarray(dg,float), np.asarray(T,float)
    if not np.all(np.isfinite(dg)) or not np.all(np.isfinite(T)&(T>0)):
        raise ValueError('Invalid energy or temperature')
    return 1000*dg/(R*T)

def estimate_delta_mu(S1,S2,T):
    if not all(np.isfinite(v) and v>0 for v in (S1,S2,T)):
        raise ValueError('Invalid inputs')
    return R*T*(np.log(S2)-np.log(S1))/1000

def polymorph_profiles(pH,pKa,logS0,dg,T,kind='acid'):
    a=log_solubility(pH,pKa,logS0,kind)
    return a,a+log_polymorph_ratio(dg,T)/np.log(10)

def salt_profile(pH,pKa,logS0,logKsp,logAX):
    if not all(np.isfinite(v) for v in (pKa,logS0,logKsp,logAX)):
        raise ValueError('Invalid parameters')
    pH=np.asarray(pH,float)
    cs=logKsp-logAX
    boundary=pKa+logS0-cs
    a=log_solubility(pH,pKa,logS0,'base')
    b=log_solubility(pH,pKa,cs,'acid')
    return dict(pHmax=boundary,logSmax=np.logaddexp(logS0*np.log(10),cs*np.log(10))/np.log(10),log_free=a,log_salt=b,log_equilibrium=np.minimum(a,b),phase=np.where(np.isclose(pH,boundary,rtol=0,atol=1e-8),'coexistence',np.where(pH<boundary,'salt','free_base')))

def precipitation(time,C0,Seq,k,lag=0.,volume_L=1.):
    t=np.asarray(time,float)
    if not np.all(np.isfinite(t)&(t>=0)) or not all(np.isfinite(v) for v in (C0,Seq,k,lag,volume_L)) or not (C0>=Seq>0 and k>=0 and lag>=0 and volume_L>0):
        raise ValueError('Invalid kinetic parameters')
    u=np.maximum(0,t-lag)
    c=Seq+(C0-Seq)*np.exp(-k*u)
    return dict(concentration=c,supersaturation=c/Seq,dissolved=volume_L*c,precipitated=volume_L*(C0-Seq)*(-np.expm1(-k*u)))

def fit_precipitation(time,observed):
    t,y=np.asarray(time,float),np.asarray(observed,float)
    if t.ndim!=1 or t.shape!=y.shape or np.unique(t).size<5 or not np.all(np.isfinite(t)&(t>=0)) or not np.all(np.isfinite(y)&(y>0)) or np.ptp(y)<=1e-10*max(y):
        raise ValueError('Insufficient or invalid data')
    def residuals(x):
        s,d,k,l=x
        return precipitation(t,s+d,s,k,l)['concentration']-y
    fits=[least_squares(residuals,[y.min()*.9,np.ptp(y),k,l],bounds=([1e-15,0,0,0],[np.inf,np.inf,np.inf,t.max()]),x_scale='jac',gtol=1e-12,ftol=1e-12,xtol=1e-12) for k in (.05,.15,.5) for l in (0,t.max()/5,t.max()/2)]
    valid=[f for f in fits if f.success]
    if not valid: raise RuntimeError('Fit failed')
    f=min(valid,key=lambda f:f.cost)
    s,d,k,l=f.x
    return dict(Seq=s,C0=s+d,k=k,lag=l,RMSE=np.sqrt(np.mean(f.fun**2)),condition=np.linalg.cond(f.jac),residuals=f.fun)

def nucleation(gamma,sigma,T,Vm):
    if not all(np.isfinite(v) and v>0 for v in (gamma,T,Vm)) or not np.isfinite(sigma) or sigma<=1:
        raise ValueError('Invalid nucleation parameters')
    g=R*T*np.log(sigma)/Vm
    return 2*gamma/g,16*np.pi*gamma**3/(3*g*g)
