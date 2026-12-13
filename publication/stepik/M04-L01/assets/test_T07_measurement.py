import numpy as np
import pytest
from T07_measurement import *

@pytest.mark.parametrize('a,b',[(.04,.02),(1250,100),(1,-2)])
def test_cal(a,b):
    x=np.arange(6)*5; f=fit_calibration(x,a*x+b); assert f['a']==pytest.approx(a); assert f['b']==pytest.approx(b); assert f['R2']==pytest.approx(1)

@pytest.mark.parametrize('D',[1,5,10])
@pytest.mark.parametrize('R',[.8,.95,1])
def test_inverse(D,R):
    assert estimate_concentration(.02+.04*10*R/D,.04,.02,D,R)==pytest.approx(10)

def test_range():
    with pytest.raises(ValueError): estimate_concentration(1.2,.04,.02,working_range=(1,25))

def test_rank():
    with pytest.raises(ValueError): fit_calibration([1,1,1],[1,2,3])

m=np.array([.04,.02,.52,5,.95]); cov=np.diag(np.array([.0004,.003,.005,.025,.015])**2)
@pytest.mark.parametrize('rho',[-.9,0,.9])
def test_gum(rho):
    c=cov.copy();c[0,1]=c[1,0]=rho*np.sqrt(c[0,0]*c[1,1]); f=gum_uncertainty(*m,c);g=[]
    for i in range(5):
        d=np.zeros(5);d[i]=1e-6;g.append((gum_uncertainty(*(m+d),c)['estimate']-gum_uncertainty(*(m-d),c)['estimate'])/2e-6)
    assert np.allclose(g,f['gradient'],rtol=1e-6);assert f['u']==pytest.approx(np.sqrt(np.array(g)@c@np.array(g)),rel=1e-6)

def test_mc():
    a=monte_carlo(m,cov,100000);b=monte_carlo(m,cov,100000);assert np.array_equal(a['samples'],b['samples']);assert a['u']==pytest.approx(gum_uncertainty(*m,cov)['u'],rel=.04)

def test_cov():
    c=cov.copy();c[0,1]=c[1,0]=1
    with pytest.raises(ValueError): gum_uncertainty(*m,c)

def test_gls():
    c=np.array([[2.,.5],[.5,1.]]);r=np.array([1.,2.]);w=whiten_residuals(r,c);assert w@w==pytest.approx(r@np.linalg.solve(c,r))

@pytest.mark.parametrize('pk',[3,5,7])
def test_fit(pk):
    p=np.arange(2,9);s=10*(1+10.**(p-pk));f=fit_weighted_solubility(p,s,np.diag((s*.02)**2));assert f['S0']==pytest.approx(10);assert f['pKa']==pytest.approx(pk)

def test_optics():
    assert uv_absorbance(5,[5],20,[5000,15000])==pytest.approx(.2)

def test_design():
    assert np.linalg.det(information_matrix([3,7],5))>.9;assert abs(np.linalg.det(information_matrix([5,5],5)))<1e-12

@pytest.mark.parametrize('stock',[5,100,1000])
def test_virtual(stock):
    f=virtual_sample(5,48,stock,.8,5);assert f['dissolved']+f['solid']==pytest.approx(stock);assert f['measured']==pytest.approx(f['dissolved']*.8/5)
