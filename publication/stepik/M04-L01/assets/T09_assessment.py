"""Ученические примитивы и преподавательские расчёты; приёмка отложена."""
import numpy as np
from scipy.optimize import least_squares
from T04_solubility import log_solubility
from T05_polyprotic import log_solubility_poly, polyprotic_speciation
from T07_measurement import estimate_concentration

def restore(A,D,R,a=.02,b=.02):
    A,D,R=np.broadcast_arrays(np.asarray(A,float),np.asarray(D,float),np.asarray(R,float))
    return np.array([float(estimate_concentration(y,a,b,d,r,working_range=(1,25))) for y,d,r in zip(A.ravel(),D.ravel(),R.ravel())]).reshape(A.shape)

def predict_solubility(pH,logS0,pKa,stock=None):
    l=log_solubility(pH,pKa,logS0,"acid")
    if stock is not None:
        if not np.isfinite(stock) or stock<=0: raise ValueError("Invalid stock")
        l=np.minimum(l,np.log10(stock))
    return 10**l

def predict_ampholyte(pH,logS0,p1,p2,stock):
    if not np.isfinite(stock) or stock<=0 or p2<p1: raise ValueError("Invalid parameters")
    return 10**np.minimum(log_solubility_poly(pH,[p1,p2],logS0,1),np.log10(stock))

def fit_case(pH,c,stock,kind):
    pH,c=np.asarray(pH,float),np.asarray(c,float)
    if pH.ndim!=1 or pH.shape!=c.shape or not np.all(np.isfinite(pH)&np.isfinite(c)&(c>0)) or np.unique(pH).size<4: raise ValueError("Invalid data")
    if kind=="acid":
        fn=lambda t:predict_solubility(pH,t[0],t[1],stock)
        starts=[[1,4],[2,5],[0,3]]; bounds=([-8,-5],[8,20])
    elif kind=="ampholyte":
        fn=lambda t:predict_ampholyte(pH,t[0],t[1],t[1]+t[2],stock)
        starts=[[1,6,3],[0,4,5],[2,8,2]]; bounds=([-8,-5,0],[8,20,25])
    else: raise ValueError("Invalid kind")
    fits=[least_squares(lambda t:np.log10(fn(t))-np.log10(c),s,bounds=bounds) for s in starts]
    f=min((f for f in fits if f.success),key=lambda f:f.cost)
    return dict(parameters=f.x,residuals=f.fun,RMSE=np.sqrt(np.mean(f.fun**2)),condition=np.linalg.cond(f.jac),active_bounds=f.active_mask)

def score_rubric(scores):
    if len(scores)!=3 or any(type(s) is not int or not 0<=s<=3 for s in scores): raise ValueError("Invalid scores")
    return sum(scores)
