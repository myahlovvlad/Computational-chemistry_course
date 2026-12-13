import numpy as np
import pytest
from T04_solubility import log_solubility, equilibrium_state, fit_parameters

@pytest.mark.parametrize('kind',['acid','base'])
@pytest.mark.parametrize('pk',[2,5,10])
@pytest.mark.parametrize('stock',[0,1e-6,1e-3,1])
def test_balance(kind,pk,stock):
    p=np.linspace(0,14,281)
    f=equilibrium_state(p,pk,1e-5,stock,kind)
    assert np.allclose(f['neutral']+f['ionized'],f['total'],rtol=1e-12,atol=1e-15)
    assert np.allclose(f['solid']+f['total'],stock)
    assert np.all(f['total']<=stock)
    assert np.all(f['neutral']<=1e-5+1e-15)
    assert np.all(np.diff(f['logS'])*(1 if kind=='acid' else -1)>=-1e-12)
    assert log_solubility(pk,pk,-5,kind)==pytest.approx(np.log10(2e-5))

@pytest.mark.parametrize('kind',['acid','base'])
@pytest.mark.parametrize('pk',[4,6,8])
def test_fit(kind,pk):
    p=np.arange(1,13)
    s=10**log_solubility(p,pk,-5,kind)
    f=fit_parameters(p,s,kind)
    assert f['pKa']==pytest.approx(pk,abs=1e-6)
    assert f['logS0']==pytest.approx(-5,abs=1e-6)

@pytest.mark.parametrize('bad',[np.nan,np.inf,-np.inf])
def test_bad(bad):
    with pytest.raises(ValueError): log_solubility(bad,5,-5)
    with pytest.raises(ValueError): fit_parameters([1,2,3],[1,2,bad])

def test_extreme():
    assert np.all(np.isfinite(log_solubility([-1000,1000],5,-5)))
    with pytest.raises(ValueError): equilibrium_state(5,5,0,1)
    with pytest.raises(ValueError): equilibrium_state(5,5,1,-1)
    with pytest.raises(ValueError): log_solubility(5,5,-5,'x')
