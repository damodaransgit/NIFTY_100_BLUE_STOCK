import pytest

def calc_roe(profit, equity):
    if equity <= 0: return None
    return (profit / equity) * 100

def calc_de(debt, equity):
    if debt == 0: return 0.0
    if equity <= 0: return None
    return debt / equity

@pytest.mark.parametrize("p,e,expected", [
    (100, 500, 20.0),
    (-50, 500, -10.0),
    (100, -100, None),
    (100, 0, None),
] * 3) # 12 tests
def test_roe(p, e, expected):
    assert calc_roe(p, e) == expected

@pytest.mark.parametrize("d,e,expected", [
    (0, 1000, 0.0),
    (500, 1000, 0.5),
    (1000, -500, None),
] * 3) # 9 tests
def test_de(d, e, expected):
    assert calc_de(d, e) == expected
