import numpy as np
import pytest
from T05_polyprotic import *
from T03_speciation import speciation
from T04_solubility import log_solubility

@pytest.mark.parametrize('pks,z', [([2.34,9.6],1),([1.88,3.65,9.6],1),([2.18,8.95,10.53],2),([4,7],0),([8,3],1)])
def test_distribution(pks,z):
    p=np.linspace(-10,25,701); f=polyprotic_speciation(p,pks)
    assert np.allclose(f.sum(-1),1,atol=1e-12,rtol=0)
    assert np.all((f>=0)&(f<=1+1e-12))
    assert np.all(np.diff(mean_charge(p,pks,z))<=1e-12)
    q=z-np.arange(len(pks)+1); v=np.sum(f*q*q,axis=-1)-mean_charge(p,pks,z)**2
    assert np.allclose((mean_charge(p+1e-4,pks,z)-mean_charge(p-1e-4,pks,z))/2e-4,-np.log(10)*v,atol=1e-7)

@pytest.mark.parametrize('kind,idx',[('acid',0),('base',1)])
@pytest.mark.parametrize('pk',[2,5,10])
def test_previous(kind,idx,pk):
    p=np.linspace(-5,20,501); f=polyprotic_speciation(p,[pk])
    assert np.allclose(f[:,idx],speciation(p,pk,kind)['neutral'])
    assert np.allclose(log_solubility_poly(p,[pk],-5,idx),log_solubility(p,pk,-5,kind))

@pytest.mark.parametrize('pks',[[2.34,9.6],[3,8],[4,4],[8,3]])
def test_minimum(pks):
    pi=np.mean(pks); assert isoelectric_point(pks,1)==pytest.approx(pi)
    l=log_solubility_poly(pi,pks,-4,1)
    assert 10**l==pytest.approx(1e-4*(1+2*10**((pks[0]-pks[1])/2)))
    assert np.all(log_solubility_poly(np.array([pi-1,pi+1]),pks,-4,1)>l)

@pytest.mark.parametrize('stock',[0,1e-6,1e-4,1e-2])
def test_balance(stock):
    f=equilibrium_state(np.linspace(0,14,281),[3,8],1e-4,stock)
    assert np.allclose(f['forms'].sum(-1),f['total'])
    assert np.allclose(f['total']+f['solid'],stock)
    assert np.all(f['total']<=stock)

@pytest.mark.parametrize('pks,s0',[([3,9],50),([3,8],100),([5,7],.01)])
def test_fit(pks,s0):
    p=np.arange(1,12); s=10**log_solubility_poly(p,pks,np.log10(s0),1); f=fit_ampholyte(p,s)
    assert f['S0']==pytest.approx(s0,rel=1e-6)
    assert [f['pKa1'],f['pKa2']]==pytest.approx(pks,abs=1e-6)

@pytest.mark.parametrize('f',[.01,.1,.5,.9,.99])
def test_micro(f):
    a,b,c,d=microconstants(1e-3,1e-8,f)
    assert a+b==pytest.approx(1e-3)
    assert a*c==pytest.approx(b*d,rel=1e-12,abs=0)
    assert a*c/(a+b)==pytest.approx(1e-8)

@pytest.mark.parametrize('smiles,z',[('[NH3+]CC(=O)O',1),('[NH3+]CC(=O)[O-]',0),('NCC(=O)O',0),('NCC(=O)[O-]',-1)])
def test_rdkit(smiles,z):
    from rdkit import Chem
    from rdkit.Chem import Descriptors
    m=Chem.MolFromSmiles(smiles); assert m is not None and Chem.GetFormalCharge(m)==z
    assert Descriptors.MolWt(m)>0 and Descriptors.TPSA(m)>0

def test_invalid():
    for p,k in [(np.nan,[3]),(1,[]),(1,[np.inf])]:
        with pytest.raises(ValueError): log_fractions(p,k)
    with pytest.raises(ValueError): isoelectric_point([4,7],0)
    with pytest.raises(ValueError): log_solubility_poly(5,[3,8],-4,3)
    with pytest.raises(ValueError): fit_ampholyte([1,2,3],[1,2,3])
    with pytest.raises(ValueError): microconstants(1,1,1)

def test_extreme():
    f=polyprotic_speciation([-1000,1000],[3,8])
    assert np.allclose(f,[[1,0,0],[0,0,1]])
    assert np.all(np.isfinite(log_solubility_poly([-1000,1000],[3,8],-4,1)))
