import numpy as np
from scipy.optimize import least_squares
from scipy.linalg import solve_triangular
from T04_solubility import log_solubility
from T05_polyprotic import polyprotic_speciation


def fit_calibration(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float)
    if x.ndim!=1 or x.shape!=y.shape or x.size<3 or np.unique(x).size<2 or not np.all(np.isfinite(x)&np.isfinite(y)&(x>=0)):
        raise ValueError('Invalid calibration')
    X=np.column_stack((x,np.ones_like(x)))
    coef,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank!=2 or coef[0]<=0: raise ValueError('Invalid slope or rank')
    r=y-X@coef; dof=x.size-2; var=r@r/dof
    _,s,V=np.linalg.svd(X,full_matrices=False)
    cov=var*(V.T/s**2)@V
    return dict(a=coef[0],b=coef[1],covariance=cov,residuals=r,R2=1-r@r/np.sum((y-y.mean())**2),range=(x.min(),x.max()),dof=dof)


def estimate_concentration(y,a,b,D=1.,R=1.,working_range=None):
    y=np.asarray(y,float)
    if not all(np.isfinite(v) for v in (a,b,D,R)) or not (a>0 and D>=1 and 0<R<=1) or not np.all(np.isfinite(y)):
        raise ValueError('Invalid measurement')
    c=(y-b)/a
    if working_range is not None:
        lo,hi=working_range
        if not np.isfinite(lo+hi) or not 0<=lo<hi or np.any((c<lo)|(c>hi)): raise ValueError('Outside working range')
    return D*c/R


def gum_uncertainty(a,b,y,D,R,cov):
    S=float(estimate_concentration(y,a,b,D,R)); cov=np.asarray(cov,float)
    if cov.shape!=(5,5) or not np.all(np.isfinite(cov)) or not np.allclose(cov,cov.T,rtol=1e-10,atol=1e-15) or np.linalg.eigvalsh(cov).min() < -1e-12*max(np.max(np.abs(cov)),1e-30): raise ValueError('Invalid covariance')
    g=np.array([-S/a,-D/(a*R),D/(a*R),S/D,-S/R])
    return dict(estimate=S,u=np.sqrt(max(0,g@cov@g)),gradient=g)


def monte_carlo(mean,cov,n=100000,seed=42):
    # Correlated a,b,y via Gaussian latent variables; positive a via lognormal.
    # D and R independent of other inputs; D-1 lognormal and R beta.
    m=np.asarray(mean,float); cov=np.asarray(cov,float)
    if m.shape!=(5,) or not isinstance(n,int) or n<2: raise ValueError('Invalid simulation')
    gum_uncertainty(*m,cov)
    if np.any(cov[3:,:3]!=0) or cov[3,4]!=0: raise ValueError('Unsupported D/R correlation')
    a,b,y,D,R=m; v=np.diag(cov)
    if (D==1 and v[3]>0) or (R==1 and v[4]>0) or (v[4]>0 and v[4]>=R*(1-R)): raise ValueError('Invalid bounded moments')
    rng=np.random.default_rng(seed)
    la=np.log1p(v[0]/a**2); latent=cov[:3,:3].copy(); latent[0,0]=la; latent[0,1:]/=a; latent[1:,0]/=a
    z=rng.multivariate_normal([np.log(a)-la/2,b,y],latent,size=n,check_valid='raise')
    aa=np.exp(z[:,0]); dd=np.full(n,D); rr=np.full(n,R)
    if v[3]>0:
        ld=np.log1p(v[3]/(D-1)**2); dd=1+rng.lognormal(np.log(D-1)-ld/2,np.sqrt(ld),n)
    if v[4]>0:
        q=R*(1-R)/v[4]-1; rr=rng.beta(R*q,(1-R)*q,n)
    s=dd*(z[:,2]-z[:,1])/(aa*rr)
    return dict(mean=s.mean(),u=s.std(ddof=1),interval=np.quantile(s,[.025,.975]),samples=s)


def whiten_residuals(r,cov):
    r,cov=np.asarray(r,float),np.asarray(cov,float)
    if r.ndim!=1 or cov.shape!=(r.size,r.size) or not np.all(np.isfinite(cov)) or not np.all(np.isfinite(r)) or not np.allclose(cov,cov.T): raise ValueError('Invalid covariance')
    return solve_triangular(np.linalg.cholesky(cov),r,lower=True)


def fit_weighted_solubility(pH,S,cov):
    pH,S,cov=np.asarray(pH,float),np.asarray(S,float),np.asarray(cov,float)
    if pH.ndim!=1 or pH.shape!=S.shape or np.unique(pH).size<3 or not np.all(np.isfinite(pH)&np.isfinite(S)&(S>0)): raise ValueError('Invalid data')
    def residual(t): return whiten_residuals(S-10**log_solubility(pH,t[1],t[0],'acid'),cov)
    f=least_squares(residual,[np.log10(S.min()),np.median(pH)],bounds=([-12,-5],[12,20]))
    if not f.success: raise RuntimeError(f.message)
    return dict(S0=10**f.x[0],pKa=f.x[1],chi2=f.fun@f.fun,reduced_chi2=(f.fun@f.fun)/(S.size-2),residuals=f.fun,condition=np.linalg.cond(f.jac))


def uv_absorbance(pH,pKas,C,eps,path=1.):
    f=polyprotic_speciation(pH,pKas); eps=np.asarray(eps,float)
    if eps.shape!=(f.shape[-1],) or not np.all(np.isfinite(eps)&(eps>=0)) or not np.isfinite(C) or C<0 or not np.isfinite(path) or path<=0: raise ValueError('Invalid optical parameters')
    return path*C*1e-6*(f@eps)


def information_matrix(pH,pKa):
    f=polyprotic_speciation(pH,[pKa]); J=np.column_stack((np.ones(f.shape[0]),-f[:,1])); return J.T@J


def virtual_sample(pH,t,stock,R,D,particles=0.):
    if not all(np.isfinite(v) for v in (pH,t,stock,R,D,particles)) or not (t>=0 and stock>=0 and 0<R<=1 and D>=1 and particles>=0): raise ValueError('Invalid experiment')
    S=10**log_solubility(pH,5,1,'acid'); c=min(stock,S*(-np.expm1(-.3*t)))
    return dict(dissolved=c,solid=stock-c,measured=(R*c+particles)/D,saturation=S)
