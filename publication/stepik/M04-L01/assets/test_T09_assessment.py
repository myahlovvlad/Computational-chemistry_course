import numpy as np
import pytest
from T09_assessment import *
def test_restore(): assert restore(.404,50,.96)==pytest.approx(1000)
def test_range():
    with pytest.raises(ValueError): restore(1.2,1,1)
def test_stock(): assert np.all(predict_solubility(np.arange(15),1,4,1000)<=1000)
def test_amph(): assert predict_ampholyte(7.3,1,6,8.6,2000)==pytest.approx(10*(1+2*10**(-1.3)))
@pytest.mark.parametrize("kind",["acid","ampholyte"])
def test_fit(kind):
    p=np.arange(2.,12.)
    if kind=="acid": c=predict_solubility(p,1.4,4.2,1000); expected=[1.4,4.2]
    else: c=predict_ampholyte(p,1,6,8.6,2000);expected=[1,6,2.6]
    assert fit_case(p,c,1000 if kind=="acid" else 2000,kind)["parameters"]==pytest.approx(expected,abs=1e-5)
def test_rubric():
    assert score_rubric([3,3,3])==9
    with pytest.raises(ValueError): score_rubric([4,0,0])
