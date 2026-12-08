import math
import pytest
from pricing import Leg, analyze, payoff_states

CROSS = 'Cross-venue YES / NO'
FED = 'Complete set: Fed decision'
BTC = 'Nested Bitcoin thresholds'


def base():
    return [Leg('A YES', .38, .40, .07), Leg('B NO', .53, .55, .04)]


def test_presentation_example():
    # 100 sets: $95 premiums; fees $1.68 + $0.99; $97.67 cash.
    # 6-month growth factor 1.020201340026756 (independent calculator benchmark).
    r = analyze(base(), CROSS)
    assert r['midpoint_edge'] == pytest.approx(7)
    assert r['spread'] == pytest.approx(2)
    assert r['gross'] == pytest.approx(5)
    assert r['fee'] == pytest.approx(2.67)
    assert r['cash'] == pytest.approx(97.67)
    assert r['carry'] == pytest.approx(1.973064879, abs=1e-7)
    assert r['worst'] == pytest.approx(.356935121, abs=1e-7)
    assert r['rows'][0][2] == pytest.approx(2.33)


def test_frictionless_parity():
    r = analyze([Leg('YES', .4,.4,0),Leg('NO',.6,.6,0)], CROSS, 1,0,0)
    assert r['worst'] == pytest.approx(0)


def test_discounted_parity():
    # PV of $1 at rT = .02 is .9801986733067553.
    r = analyze([Leg('YES',.4,.4,0),Leg('NO',.5801986733067553,.5801986733067553,0)], CROSS, 1,.04,.5)
    assert r['worst'] == pytest.approx(0, abs=1e-12)


def test_spread_erases_midpoint_edge():
    r = analyze([Leg('YES',.46,.52,0),Leg('NO',.46,.52,0)], CROSS, 1,0,0)
    assert r['midpoint_edge'] == pytest.approx(.02)
    assert r['gross'] == pytest.approx(-.04)
    assert r['worst'] == pytest.approx(-.04)


def test_fees_can_erase_edge():
    r = analyze([Leg('YES',.49,.49,.07),Leg('NO',.49,.49,.07)], CROSS, 1,0,0)
    assert r['gross'] == pytest.approx(.02)
    assert r['worst'] == pytest.approx(-.014986)


def test_mismatched_rules():
    r = analyze(base(), CROSS, 100, 0, 0, False)
    assert sorted(x[1] for x in r['rows']) == [0,100,100,200]
    assert r['worst'] == pytest.approx(-97.67)
    assert r['best'] == pytest.approx(102.33)
    assert r['mismatch_break_even'] == pytest.approx(.0233)


def test_complete_set():
    r = analyze([Leg(str(i), p,p,0) for i,p in enumerate([.40,.35,.20])],FED,1,0,0)
    assert [x[1] for x in r['rows']] == [1,1,1]
    assert r['worst'] == pytest.approx(.05)


def test_nested_thresholds():
    r = analyze([Leg('lower YES',.55,.55,0),Leg('higher NO',.42,.42,0)], BTC,1,0,0)
    assert [x[1] for x in r['rows']] == [1,2,1]
    assert r['worst'] == pytest.approx(.03)
    assert r['best'] == pytest.approx(1.03)


def test_quantity_scaling():
    a = analyze(base(),CROSS,1)
    b = analyze(base(),CROSS,100)
    assert b['worst'] == pytest.approx(100*a['worst'])


def test_fee_endpoints_and_peak():
    assert Leg('zero',0,0,.07).fee == 0
    assert Leg('one',1,1,.07).fee == 0
    assert Leg('half',.5,.5,.07).fee == pytest.approx(.0175)


def test_zero_cash():
    r = analyze([Leg('YES',0,0,0),Leg('NO',0,0,0)],CROSS,1,0,0)
    assert r['worst'] == 1
    assert r['return_on_cash'] is None


@pytest.mark.parametrize('bid,ask,fee',[(.6,.5,0),(-.1,.5,0),(0,1.1,0),(0,.5,-.1),(0,.5,float('nan'))])
def test_invalid_quotes(bid,ask,fee):
    with pytest.raises(ValueError): Leg('bad',bid,ask,fee)


@pytest.mark.parametrize('q,r,t',[(0,0,0),(1.5,0,0),(1,-.1,0),(1,0,-1),(1,float('inf'),0)])
def test_invalid_trade(q,r,t):
    with pytest.raises(ValueError): analyze(base(),CROSS,q,r,t)


def test_wrong_leg_count():
    with pytest.raises(ValueError): analyze(base(),FED)
