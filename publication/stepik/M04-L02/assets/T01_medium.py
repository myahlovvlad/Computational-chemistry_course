"""Концентрационные шкалы и стандартные состояния. Приёмка отложена."""
import numpy as np
R=8.314462618

def concentration_scales(c,solute_mw,solvent_mw,density):
    if not all(np.isfinite(v) for v in (c,solute_mw,solvent_mw,density)) or c<0 or min(solute_mw,solvent_mw,density)<=0:
        raise ValueError("Некорректные параметры")
    ms=c*solute_mw/1000
    m=density-ms
    if m<=0: raise ValueError("Нарушен материальный баланс")
    return dict(molarity_mol_L=c,molality_mol_kg=c/m,mole_fraction=c/(c+1000*m/solvent_mw),mass_fraction=ms/density,mass_concentration_g_L=c*solute_mw)

def molality_to_molarity(b,mw,density):
    if not all(np.isfinite(v) for v in (b,mw,density)) or b<0 or min(mw,density)<=0: raise ValueError("Некорректные параметры")
    return density*b/(1+b*mw/1000)

def chemical_potential_shift(activity,temperature=298.15):
    a=np.asarray(activity,float)
    if not np.isfinite(temperature) or temperature<=0 or not np.all(np.isfinite(a)&(a>0)): raise ValueError("Некорректная активность или температура")
    return R*temperature*np.log(a)/1000

def equivalents_umol_L(mg_L,mw,nu=1):
    if not all(np.isfinite(v) for v in (mg_L,mw,nu)) or mg_L<0 or mw<=0 or nu<=0 or int(nu)!=nu: raise ValueError("Некорректная основа")
    return 1000*mg_L*nu/mw

def gas_standard_shift(T=298.15,c_mol_L=1,p_Pa=100000):
    if not all(np.isfinite(v) and v>0 for v in (T,c_mol_L,p_Pa)): raise ValueError("Некорректный стандарт")
    return R*T*np.log(1000*c_mol_L*R*T/p_Pa)/1000
