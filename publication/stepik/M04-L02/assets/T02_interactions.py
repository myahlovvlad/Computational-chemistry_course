"""Парные потенциалы, единицы nm, kJ/mol, e; приёмка отложена."""
import numpy as np
from scipy.optimize import least_squares
K=138.935456

def _r(r):
    r=np.asarray(r,float)
    if not np.all(np.isfinite(r)&(r>0)): raise ValueError("Invalid distance")
    return r

def _finite_result(fn):
    try:
        with np.errstate(over="raise",divide="raise",invalid="raise"):
            v=fn()
    except FloatingPointError as e: raise ValueError("Numerical range exceeded") from e
    if not np.all(np.isfinite(v)): raise ValueError("Nonfinite result")
    return v

def coulomb_energy(r,z1,z2,epsilon_r=1):
    r=_r(r)
    if not all(np.isfinite(x) for x in (z1,z2,epsilon_r)) or epsilon_r<=0: raise ValueError("Invalid electrostatic parameters")
    return _finite_result(lambda: K*np.float64(z1)*z2/epsilon_r/r)

def coulomb_force(r,z1,z2,epsilon_r=1):
    r=_r(r)
    return _finite_result(lambda: coulomb_energy(r,z1,z2,epsilon_r)/r)

def _lj(r,epsilon,sigma,force=False):
    r=_r(r)
    if not all(np.isfinite(x) and x>0 for x in (epsilon,sigma)): raise ValueError("Invalid LJ parameters")
    def calc():
        s6=(sigma/r)**6
        return 24*epsilon/r*(2*s6*s6-s6) if force else 4*epsilon*(s6*s6-s6)
    return _finite_result(calc)

def lennard_jones_energy(r,epsilon,sigma): return _lj(r,epsilon,sigma)
def lennard_jones_force(r,epsilon,sigma): return _lj(r,epsilon,sigma,True)
def equilibrium_distance(sigma):
    if not np.isfinite(sigma) or sigma<=0: raise ValueError("Invalid sigma")
    return _finite_result(lambda:np.float64(sigma)*2**(1/6))
def curvature(epsilon,sigma):
    if not np.isfinite(epsilon) or epsilon<=0: raise ValueError("Invalid epsilon")
    return _finite_result(lambda:72*np.float64(epsilon)/equilibrium_distance(sigma)**2)
def mix(ei,ej,si,sj):
    if not all(np.isfinite(x) and x>0 for x in (ei,ej,si,sj)): raise ValueError("Invalid mixing parameters")
    return _finite_result(lambda:np.sqrt(ei)*np.sqrt(ej)),si/2+sj/2
def combined(r,z1,z2,epsilon_r,epsilon,sigma):
    return _finite_result(lambda:coulomb_energy(r,z1,z2,epsilon_r)+lennard_jones_energy(r,epsilon,sigma))
def fit_lennard_jones(r,energy):
    r,y=_r(r),np.asarray(energy,float)
    if r.ndim!=1 or r.shape!=y.shape or np.unique(r).size<3 or not np.all(np.isfinite(y)): raise ValueError("Invalid data")
    bounds=(np.log([1e-6,.05]),np.log([100,2]))
    fits=[least_squares(lambda t:lennard_jones_energy(r,*np.exp(t))-y,np.log(s),bounds=bounds,x_scale="jac") for s in [(1,.3),(.5,.5),(2,.2)]]
    valid=[f for f in fits if f.success]
    if not valid: raise RuntimeError("Fit failed")
    f=min(valid,key=lambda f:f.cost);e,s=np.exp(f.x)
    return dict(epsilon_kJ_mol=e,sigma_nm=s,RMSE=np.sqrt(np.mean(f.fun**2)),condition=np.linalg.cond(f.jac),rank=np.linalg.matrix_rank(f.jac),active_bounds=f.active_mask,residuals=f.fun,C6=4*e*s**6)
def molecular_descriptors(mol):
    from rdkit import Chem
    from rdkit.Chem import AllChem,Descriptors,Lipinski
    if mol is None: raise ValueError("Invalid structure")
    mh=Chem.AddHs(Chem.Mol(mol))
    AllChem.ComputeGasteigerCharges(mh,throwOnParamFailure=True)
    q=np.array([float(at.GetProp("_GasteigerCharge")) for at in mh.GetAtoms()])
    if not np.all(np.isfinite(q)): raise ValueError("Nonfinite partial charges")
    return dict(HBA=Lipinski.NumHAcceptors(mol),HBD=Lipinski.NumHDonors(mol),TPSA=Descriptors.TPSA(mol),MolLogP=Descriptors.MolLogP(mol),formal_charge=Chem.GetFormalCharge(mol),partial_charges=q)
