"""Дискретные ансамбли и термодинамические модели. Энергии кДж/моль."""
import numpy as np
from scipy.special import logsumexp, expit
R=.008314462618
BORN_K=69.467728

def _rt(T):
    if not np.isfinite(T) or T<=0: raise ValueError("Invalid temperature")
    rt=R*T
    if rt<=0 or not np.isfinite(rt): raise ValueError("Temperature outside numerical range")
    return rt

def _safe(fn):
    try:
        with np.errstate(over="raise",invalid="raise",divide="raise"):
            out=fn()
    except FloatingPointError as e: raise ValueError("Numerical range exceeded") from e
    if not np.all(np.isfinite(out)): raise ValueError("Nonfinite result")
    return out

def _ensemble(energies,T,degeneracy=None):
    E=np.asarray(energies,float);rt=_rt(T)
    g=np.ones_like(E) if degeneracy is None else np.asarray(degeneracy,float)
    if E.ndim!=1 or E.size==0 or not np.all(np.isfinite(E)) or g.shape!=E.shape or not np.all(np.isfinite(g)&(g>=1)&(g==np.floor(g))): raise ValueError("Invalid ensemble")
    E0=E.min()
    w=_safe(lambda:np.log(g)-(E-E0)/rt)
    lz=logsumexp(w);lp=w-lz;p=np.exp(lp)
    return E,g,rt,E0,p,lp,lz

def boltzmann_distribution(energies,temperature,degeneracy=None):
    E,g,rt,E0,p,lp,lz=_ensemble(energies,temperature,degeneracy)
    return p,_safe(lambda:lz-E0/rt)

def canonical_thermodynamics(energies,temperature,degeneracy=None):
    E,g,rt,E0,p,lp,lz=_ensemble(energies,temperature,degeneracy)
    mean=_safe(lambda:E0+np.sum(p*(E-E0)))
    entropy=-R*np.sum(p*(lp-np.log(g)))
    A=_safe(lambda:E0-rt*lz)
    return dict(probabilities=p,mean_energy_kJ_mol=mean,entropy_kJ_mol_K=entropy,helmholtz_kJ_mol=A)

def gibbs(dH_kJ_mol,dS_J_mol_K,T):
    _rt(T)
    return _safe(lambda:np.asarray(dH_kJ_mol,float)-np.asarray(dS_J_mol_K,float)*T/1000)

def dissolution_log10_activity(sub,solv,T):
    return _safe(lambda:-(np.asarray(sub,float)+np.asarray(solv,float))/(_rt(T)*np.log(10)))

def born_energy(z,radius_nm,epsilon_r):
    z,r,e=np.broadcast_arrays(np.asarray(z,float),np.asarray(radius_nm,float),np.asarray(epsilon_r,float))
    if not np.all(np.isfinite(z)&np.isfinite(r)&(r>0)&np.isfinite(e)&(e>=1)): raise ValueError("Invalid Born inputs")
    return _safe(lambda:-BORN_K*z*z/r*(1-1/e))

def born_transfer(z,radius_nm,epsilon_A,epsilon_B):
    return _safe(lambda:born_energy(z,radius_nm,epsilon_B)-born_energy(z,radius_nm,epsilon_A))

def transfer_log10_K(solv_A,solv_B,T):
    return _safe(lambda:(np.asarray(solv_A,float)-np.asarray(solv_B,float))/(_rt(T)*np.log(10)))

def extraction_fraction(log10_K,volume_A,volume_B):
    if not all(np.isfinite(x) and x>0 for x in (volume_A,volume_B)) or not np.all(np.isfinite(log10_K)): raise ValueError("Invalid partition inputs")
    return expit(_safe(lambda:np.asarray(log10_K,float)*np.log(10)+np.log(volume_B)-np.log(volume_A)))

def free_energy_perturbation(delta_U,temperature):
    d=np.asarray(delta_U,float);rt=_rt(temperature)
    if d.ndim!=1 or d.size==0 or not np.all(np.isfinite(d)): raise ValueError("Invalid sample")
    d0=d.min()
    w=_safe(lambda:-(d-d0)/rt)
    return _safe(lambda:d0-rt*(logsumexp(w)-np.log(d.size)))
