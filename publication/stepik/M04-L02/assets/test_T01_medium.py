import numpy as np
import pytest
from T01_medium import *
@pytest.mark.parametrize("c",[0,1e-6,.1,1])
@pytest.mark.parametrize("mw",[18.01528,384.43,558.64])
def test_roundtrip(c,mw):
    d=concentration_scales(c,mw,18.01528,1)
    assert molality_to_molarity(d["molality_mol_kg"],mw,1)==pytest.approx(c)
    assert 0<=d["mole_fraction"]<1
    assert 0<=d["mass_fraction"]<1
@pytest.mark.parametrize("args",[(2,800,18,1),(-1,20,18,1),(1,0,18,1),(1,20,0,1),(1,20,18,0),(np.nan,20,18,1)])
def test_invalid(args):
    with pytest.raises(ValueError): concentration_scales(*args)
def test_activity():
    assert chemical_potential_shift(1)==0
    assert chemical_potential_shift(10)==pytest.approx(5.708,abs=.002)
    with pytest.raises(ValueError): chemical_potential_shift(0)
@pytest.mark.parametrize("mw,nu",[(558.64,1),(1155.36,2),(1209.41,2)])
def test_equiv(mw,nu): assert equivalents_umol_L(100,mw,nu)*mw/nu==pytest.approx(100000)
def test_standard(): assert gas_standard_shift()==pytest.approx(7.9585,abs=.01)
