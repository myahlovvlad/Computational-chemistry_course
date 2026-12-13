import json
from pathlib import Path
import numpy as np
import pytest
from T08_research import *
CAT=json.loads(Path(__file__).with_name("T08-experiment-catalog.json").read_text(encoding="utf-8"))
def test_budget():
    s=ResearchState(CAT);s.start("H02");s.acquire("E02");s.acquire("E02");assert s.budget==8
    s.acquire("E06");s.acquire("E07");assert s.budget==0
    with pytest.raises(ValueError): s.acquire("E01")
    assert len(s.finish("Ограниченный вывод")["evidence"])==3
def test_locked():
    s=ResearchState(CAT)
    with pytest.raises(ValueError): s.view("E02")
def test_mass(): assert mass_to_molar(.38443,384.43)==pytest.approx(1)
def test_recovery(): assert estimate_concentration(.042,.2,.01,1,.64)==pytest.approx(.25)
def test_base(): assert np.all(np.diff(log_solubility([3,5,7],5,-4,"base"))<0)
def test_cov():
    m=[.2,.01,.042,1,.64]; c=np.diag(np.array([.003,.0005,.0008,0,.02])**2);u=gum_uncertainty(*m,c)["u"];c[0,1]=c[1,0]=-.5*.003*.0005;assert gum_uncertainty(*m,c)["u"]!=pytest.approx(u)
def test_split():
    with pytest.raises(ValueError): check_split([1,2],[2,3])
def test_energy():
    with pytest.raises(ValueError): energy_from_equilibrium(87.1,58.2,298.15,"dissolution_percent")
def test_stock(): assert stock_balance(1000,100)==(100,0)
def test_aicc(): assert aicc([1,-1]*4,1)==pytest.approx(4+12/5)
@pytest.mark.parametrize("p",[0,.2,.5,1])
def test_information(p): assert experiment_information(p,.9,.95)["information_gain"]>=0
def test_loocv():
    f=loocv([1,2,3,4],[1,2,3,4],"constant")
    assert all(r["held_out"] not in r["train_indices"] for r in f["rows"])
def test_relaxation():
    t=np.array([1,8,24,48]);c=.25+.2*np.exp(-.2*(t-1));f=relaxation(t,c);assert f["Seq"]==pytest.approx(.25,abs=1e-6)
