import numpy as np
import pytest
from T03_solvation import *
@pytest.mark.parametrize("T",[150,298.15,600])
def test_ensemble(T):
    p,z=boltzmann_distribution([0,5],T,[1,10])
    assert p.sum()==pytest.approx(1)
    assert p[1]/p[0]==pytest.approx(10*np.exp(-5/(R*T)))
    assert boltzmann_distribution([100,105],T,[1,10])[0]==pytest.approx(p)
    d=canonical_thermodynamics([0,5],T,[1,10])
    assert d["entropy_kJ_mol_K"]>=0
    assert d["helmholtz_kJ_mol"]==pytest.approx(d["mean_energy_kJ_mol"]-T*d["entropy_kJ_mol_K"])
def test_gibbs(): assert gibbs(-25,-100,298.15)==pytest.approx(4.815)
def test_cycle(): assert dissolution_log10_activity(70,-40,298.15)-dissolution_log10_activity(70,-35,298.15)==pytest.approx(transfer_log10_K(-35,-40,298.15))
def test_born():
    assert born_energy(0,.2,78.4)==0
    assert born_energy(1,.2,1)==0
    assert born_energy(-2,.2,78.4)==pytest.approx(4*born_energy(1,.2,78.4))
    assert born_transfer(1,.2,2,78.4)==pytest.approx(-born_transfer(1,.2,78.4,2))
def test_partition():
    assert extraction_fraction(0,1,3)==pytest.approx(.75)
    assert extraction_fraction(3,1,1)+extraction_fraction(-3,1,1)==pytest.approx(1)
def test_fep():
    assert free_energy_perturbation([5]*10,298.15)==pytest.approx(5)
    assert free_energy_perturbation([-1000,1000],298.15)==pytest.approx(-1000+R*298.15*np.log(2))
@pytest.mark.parametrize("T",[0,-1,np.nan])
def test_bad_T(T):
    with pytest.raises(ValueError): boltzmann_distribution([0,5],T)
def test_bad_inputs():
    with pytest.raises(ValueError): boltzmann_distribution([0,5],298,[1,0])
    with pytest.raises(ValueError): born_energy(1,0,78)
    with pytest.raises(ValueError): born_energy(1e300,.2,78)
    with pytest.raises(ValueError): extraction_fraction(1,0,1)
