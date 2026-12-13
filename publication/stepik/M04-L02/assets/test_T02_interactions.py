import numpy as np
import pytest
from T02_interactions import *
@pytest.mark.parametrize("z1,z2",[(1,1),(1,-1),(0,1)])
def test_coulomb(z1,z2):
    assert np.sign(coulomb_energy(.5,z1,z2))==np.sign(z1*z2)
    assert coulomb_energy(1,z1,z2,2)==pytest.approx(coulomb_energy(.5,z1,z2)/4)
    assert coulomb_force(1,z1,z2)==pytest.approx(coulomb_force(.5,z1,z2)/4)
@pytest.mark.parametrize("r",[.32,.4,.6,1.])
def test_derivative(r):
    h=1e-6
    for energy,force,args in [(coulomb_energy,coulomb_force,(1,-1,10)),(lennard_jones_energy,lennard_jones_force,(1.2,.35))]:
        assert force(r,*args)==pytest.approx(-(energy(r+h,*args)-energy(r-h,*args))/(2*h),rel=1e-7,abs=1e-8)
@pytest.mark.parametrize("e,s",[(1.2,.35),(.8,.32)])
def test_min(e,s):
    r=equilibrium_distance(s)
    assert lennard_jones_energy(s,e,s)==pytest.approx(0)
    assert lennard_jones_energy(r,e,s)==pytest.approx(-e)
    assert lennard_jones_force(r,e,s)==pytest.approx(0,abs=1e-10)
    assert curvature(e,s)>0
    x=np.array([s*.92,s,r,1.5*s,3*s])
    fit=fit_lennard_jones(x,lennard_jones_energy(x,e,s))
    assert [fit["epsilon_kJ_mol"],fit["sigma_nm"]]==pytest.approx([e,s],rel=1e-6)
@pytest.mark.parametrize("r",[0,-1,np.nan,np.inf,1e-100])
def test_bad(r):
    with pytest.raises(ValueError): lennard_jones_energy(r,1,.35)
def test_mix(): assert mix(1,4,.2,.4)==pytest.approx((2,.3))
def test_rdkit():
    from rdkit import Chem
    d=molecular_descriptors(Chem.MolFromSmiles("CCO"))
    assert d["HBA"]==1 and d["HBD"]==1 and np.all(np.isfinite(d["partial_charges"]))
