"""Учебная оркестрация моделей; техническая приёмка отложена."""
import numpy as np
from scipy.optimize import least_squares
from T04_solubility import log_solubility, fit_parameters
from T07_measurement import estimate_concentration, gum_uncertainty
from T06_solid_phases import estimate_delta_mu

def mass_to_molar(c,mw):
    if not np.isfinite(mw) or mw<=0 or not np.all(np.isfinite(c)) or np.any(np.asarray(c)<0): raise ValueError("Invalid concentration or MW")
    return np.asarray(c)*1000/mw

def aicc(residuals,p):
    r=np.asarray(residuals,float); n=r.size; k=p+1
    if r.ndim!=1 or not np.all(np.isfinite(r)) or not isinstance(p,int) or p<1 or n<=k+1 or r@r<=0: raise ValueError("AICc undefined")
    return n*np.log((r@r)/n)+2*k+2*k*(k+1)/(n-k-1)

def model_fit(ph,s,kind):
    ph,s=np.asarray(ph,float),np.asarray(s,float)
    if ph.ndim!=1 or ph.shape!=s.shape or not np.all(np.isfinite(ph)&np.isfinite(s)&(s>0)): raise ValueError("Invalid observations")
    if kind=="constant": return dict(logS0=float(np.log10(s).mean()),boundary=False)
    return fit_parameters(ph,s,kind)

def predict(ph,fit,kind):
    if kind=="constant": return np.full_like(np.asarray(ph,float),fit["logS0"])
    return log_solubility(ph,fit["pKa"],fit["logS0"],kind)

def loocv(ph,s,kind):
    ph,s=np.asarray(ph,float),np.asarray(s,float)
    rows=[]
    for i in range(len(ph)):
        mask=np.arange(len(ph))!=i
        f=model_fit(ph[mask],s[mask],kind)
        rows.append(dict(held_out=i,train_indices=np.flatnonzero(mask).tolist(),fit=f,residual=float(np.log10(s[i])-predict([ph[i]],f,kind)[0])))
    return dict(rows=rows,RMSE=float(np.sqrt(np.mean([r["residual"]**2 for r in rows]))))

def relaxation(t,c):
    t,c=np.asarray(t,float),np.asarray(c,float)
    if t.ndim!=1 or t.shape!=c.shape or np.unique(t).size<4 or not np.all(np.isfinite(t)&np.isfinite(c)&(t>=0)&(c>0)): raise ValueError("Invalid kinetic data")
    dt=t-t.min()
    f=least_squares(lambda x:x[0]+x[1]*np.exp(-x[2]*dt)-c,[c.min()*.9,np.ptp(c),.2],bounds=(0,np.inf))
    if not f.success: raise RuntimeError(f.message)
    return dict(Seq=f.x[0],amplitude=f.x[1],k=f.x[2],t0=t.min(),residuals=f.fun)

def binary_entropy(p):
    if not np.isfinite(p) or not 0<=p<=1: raise ValueError("Invalid probability")
    return 0. if p in (0,1) else -p*np.log2(p)-(1-p)*np.log2(1-p)

def experiment_information(p,sens,spec):
    for v in (p,sens,spec): binary_entropy(v)
    q=p*sens+(1-p)*(1-spec)
    pos=p*sens/q if q>0 else None
    neg=p*(1-sens)/(1-q) if q<1 else None
    gain=binary_entropy(p)-(q*binary_entropy(pos) if pos is not None else 0)-((1-q)*binary_entropy(neg) if neg is not None else 0)
    return dict(positive=pos,negative=neg,information_gain=max(0.,gain))

def stock_balance(s,stock):
    if not all(np.isfinite(v) and v>=0 for v in (s,stock)): raise ValueError("Invalid stock")
    c=min(s,stock); return c,stock-c

def check_split(train,validation):
    if set(train)&set(validation): raise ValueError("Data leakage")
    return True

def energy_from_equilibrium(s1,s2,T,quantity="equilibrium_activity",same_composition=True):
    if quantity!="equilibrium_activity" or not same_composition: raise ValueError("Incomparable thermodynamic inputs")
    return estimate_delta_mu(s1,s2,T)

class ResearchState:
    def __init__(self,catalog,budget=10):
        if not isinstance(budget,int) or budget<0: raise ValueError("Invalid budget")
        self.catalog={x["id"]:dict(x) for x in catalog}
        if len(self.catalog)!=len(catalog) or any(not isinstance(x["cost"],int) or x["cost"]<=0 for x in catalog): raise ValueError("Invalid catalog")
        self.budget=budget; self.initial_budget=budget; self.history=[]; self.initial_hypothesis=None; self.revisions=[]; self.closed=False
    def start(self,h):
        if self.initial_hypothesis is not None or not str(h).strip(): raise ValueError("Initial hypothesis already set or empty")
        self.initial_hypothesis=str(h)
    def acquire(self,id):
        if self.closed or self.initial_hypothesis is None or id not in self.catalog: raise ValueError("Unavailable")
        if id in self.history: return self.view(id)
        item=self.catalog[id]
        if item["cost"]>self.budget: raise ValueError("Insufficient budget")
        self.budget-=item["cost"]; self.history.append(id); return dict(item)
    def view(self,id):
        if id not in self.history: raise ValueError("Evidence locked")
        return dict(self.catalog[id])
    def revise(self,text):
        if self.closed or not self.history or not str(text).strip(): raise ValueError("Invalid revision")
        self.revisions.append(dict(after=list(self.history),text=str(text)))
    def finish(self,conclusion):
        if self.closed or not self.history or not str(conclusion).strip(): raise ValueError("Invalid conclusion")
        self.closed=True
        return dict(initial_hypothesis=self.initial_hypothesis,budget=self.budget,evidence=[self.view(i) for i in self.history],revisions=self.revisions,conclusion=str(conclusion))
