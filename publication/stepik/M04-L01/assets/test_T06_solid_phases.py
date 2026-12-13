import numpy as np
import pytest
from T06_solid_phases import *

@pytest.mark.parametrize('dg',[-5,0,5,12])
@pytest.mark.parametrize('T',[273.15,298.15,373.15])
def test_thermo(dg,T):
    r=np.exp(log_polymorph_ratio(dg,T))
    assert estimate_delta_mu(20,20*r,T)==pytest.approx(dg,abs=1e-12)
    for kind in ('acid','base'):
        a,b=polymorph_profiles(np.arange(15),5,-5,dg,T,kind)
        assert np.allclose(b-a,np.log10(r))

@pytest.mark.parametrize('pka',[4,8,10])
@pytest.mark.parametrize('lx',[-4,-2,-1])
def test_salt(pka,lx):
    q=salt_profile(0,pka,-5,-6,lx); p=q['pHmax']
    f=salt_profile([p-1,p,p+1],pka,-5,-6,lx)
    assert f['log_free'][1]==pytest.approx(f['log_salt'][1])
    assert 10**f['logSmax']==pytest.approx(1e-5+10**(-6-lx))
    assert list(f['phase'])==['salt','coexistence','free_base']
    assert np.all(f['log_equilibrium']<=f['log_free']) and np.all(f['log_equilibrium']<=f['log_salt'])
    assert salt_profile(0,pka,-5,-6,lx+1)['pHmax']==pytest.approx(p+1)

@pytest.mark.parametrize('k',[0,.08,.15,1])
@pytest.mark.parametrize('lag',[0,5,8])
def test_kinetics(k,lag):
    t=np.array([0,lag,lag+1,lag+10,lag+10000]); f=precipitation(t,150,25,k,lag,.2)
    assert np.allclose(f['concentration'][:2],150)
    assert np.all(np.diff(f['concentration'])<=0)
    assert np.allclose(f['dissolved']+f['precipitated'],30)
    assert f['concentration'][-1]==pytest.approx(25 if k else 150)

@pytest.mark.parametrize('s,c,k,l',[(20,100,.15,8),(25,150,.08,5)])
def test_fit(s,c,k,l):
    t=np.array([0,2,5,8,10,15,20,30,45,60]); y=precipitation(t,c,s,k,l)['concentration']; f=fit_precipitation(t,y)
    assert [f['Seq'],f['C0'],f['k'],f['lag']]==pytest.approx([s,c,k,l],rel=1e-6,abs=1e-6)

def test_late_nonidentifiability():
    t=np.arange(15,61); a=precipitation(t,100,20,.15,8)['concentration']; c=20+80*np.exp(.15*3)
    assert np.allclose(a,precipitation(t,c,20,.15,5)['concentration'])

def test_nucleation():
    r,b=nucleation(.02,3,298.15,200e-6); r2,b2=nucleation(.02,9,298.15,200e-6)
    assert r2==pytest.approx(r/2) and b2==pytest.approx(b/4)

def test_invalid():
    with pytest.raises(ValueError): precipitation(0,10,20,.1)
    with pytest.raises(ValueError): fit_precipitation(np.arange(6),np.ones(6))
    with pytest.raises(ValueError): nucleation(.02,1,298,1e-4)
    with pytest.raises(ValueError): log_polymorph_ratio(1,0)
    with pytest.raises(ValueError): salt_profile(5,8,-5,-6,np.nan)
