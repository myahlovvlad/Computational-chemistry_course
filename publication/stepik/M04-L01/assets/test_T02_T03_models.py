import pytest
import numpy as np
from T02_model import delta_mu, dissolution
from T03_speciation import speciation, target_ph, absorbance

@pytest.mark.parametrize('T',[273,298.15,373])
@pytest.mark.parametrize('r',[.1,.5,1,2])
def test_energy(T,r):
    assert np.sign(delta_mu(r,T)) == np.sign(r-1)

@pytest.mark.parametrize('s',[5,25,100])
@pytest.mark.parametrize('mass',[0,5,60,150])
@pytest.mark.parametrize('k',[.05,.25,1])
@pytest.mark.parametrize('v',[.5,1,2])
def test_dissolution(s,mass,k,v):
    c=np.array([dissolution(t,s,k,mass,v) for t in [0,1,5,30,10000]])
    assert c[0]==0 and np.all(np.diff(c)>=0)
    assert np.all(c*v<=mass+1e-12) and np.all(c<=s)
    assert c[-1]==pytest.approx(min(s,mass/v))

@pytest.mark.parametrize('bad',[-1,float('nan'),float('inf')])
def test_invalid_t02(bad):
    with pytest.raises(ValueError): delta_mu(bad,298)
    with pytest.raises(ValueError): dissolution(bad,25,.2,60,1)

@pytest.mark.parametrize('kind',['acid','base'])
@pytest.mark.parametrize('pk',[1,4.76,8.2,13])
def test_speciation(kind,pk):
    ph=np.linspace(-5,20,501)
    f=speciation(ph,pk,kind)
    assert np.allclose(f['neutral']+f['ionized'],1,atol=1e-12,rtol=0)
    assert np.all((f['neutral']>=0)&(f['neutral']<=1))
    assert np.all((f['ionized']>=0)&(f['ionized']<=1))
    assert speciation(pk,pk,kind)['neutral']==pytest.approx(.5)
    assert np.all(np.diff(f['ionized'])*(1 if kind=='acid' else -1)>=-1e-12)

@pytest.mark.parametrize('kind',['acid','base'])
@pytest.mark.parametrize('fraction',[.01,.1,.5,.9,.99])
def test_inverse(kind,fraction):
    assert speciation(target_ph(5,fraction,kind),5,kind)['neutral']==pytest.approx(fraction)

def test_optics():
    assert absorbance(5,5,20,5000,15000)==pytest.approx(.2)
    assert np.allclose(absorbance(np.arange(15),5,20,5000,5000),.1)

@pytest.mark.parametrize('bad',[float('nan'),float('inf'),-float('inf')])
def test_invalid_t03(bad):
    with pytest.raises(ValueError): speciation(bad,5)
    with pytest.raises(ValueError): speciation(5,bad)

def test_extremes():
    f=speciation([-1000,1000],5)
    assert np.allclose(f['ionized'],[0,1])
    with pytest.raises(ValueError): speciation(5,5,'invalid')
