"""Pure pricing functions. All currency inputs are dollars per $1 contract."""
from dataclasses import dataclass
from math import expm1, isfinite


@dataclass(frozen=True)
class Leg:
    label: str
    bid: float
    ask: float
    fee_rate: float

    def __post_init__(self):
        if not all(isfinite(x) for x in (self.bid, self.ask, self.fee_rate)):
            raise ValueError('Inputs must be finite.')
        if not 0 <= self.bid <= self.ask <= 1 or not 0 <= self.fee_rate <= 1:
            raise ValueError('Require 0 <= bid <= ask <= 1 and fee rate in [0,1].')

    @property
    def midpoint(self):
        return (self.bid + self.ask) / 2

    @property
    def fee(self):
        return self.fee_rate * self.ask * (1 - self.ask)


# Each row is (state name, binary payout for each purchased leg).
def payoff_states(mode, matched=True):
    if mode == 'Cross-venue YES / NO':
        states = [('Event occurs on both venues', (1, 0)),
                  ('Event fails on both venues', (0, 1))]
        if not matched:
            states += [('A resolves NO, B resolves YES', (0, 0)),
                       ('A resolves YES, B resolves NO', (1, 1))]
        return states
    if mode == 'Complete set: Fed decision':
        return [('Cut', (1, 0, 0)), ('Hold', (0, 1, 0)), ('Hike', (0, 0, 1))]
    if mode == 'Nested Bitcoin thresholds':
        return [('BTC at or below $100k', (0, 1)),
                ('BTC above $100k, at or below $105k', (1, 1)),
                ('BTC above $105k', (1, 0))]
    raise ValueError('Unknown scenario.')


def analyze(legs, mode, quantity=100, rate=0.04, years=0.5, matched=True):
    """One unit of each leg per set; continuous carry on all cash paid.

    Fees are simplified unrounded upfront taker fees, not exchange quotes.
    Returns total-dollar quantities plus scenario-specific terminal profit.
    """
    states = payoff_states(mode, matched)
    if len(legs) != len(states[0][1]):
        raise ValueError('Wrong number of legs for selected scenario.')
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
        raise ValueError('Quantity must be a positive integer.')
    if not all(isfinite(x) for x in (rate, years)) or not 0 <= rate <= 1 or not 0 <= years <= 10:
        raise ValueError('Rate must be 0–100% and time 0–10 years.')
    mid = quantity * sum(x.midpoint for x in legs)
    premium = quantity * sum(x.ask for x in legs)
    fee = quantity * sum(x.fee for x in legs)
    cash = premium + fee
    carry = cash * expm1(rate * years)
    future_cost = cash + carry
    rows = [(name, quantity * sum(payoffs), quantity * sum(payoffs) - cash,
             quantity * sum(payoffs) - future_cost) for name, payoffs in states]
    reference_floor = min(sum(p) for _, p in payoff_states(mode, True)) * quantity
    worst = min(x[3] for x in rows)
    best = max(x[3] for x in rows)
    return dict(midpoint=mid, premium=premium, fee=fee, cash=cash, carry=carry,
                future_cost=future_cost, spread=premium-mid,
                midpoint_edge=reference_floor-mid, gross=reference_floor-premium,
                conditional_net=reference_floor-future_cost, worst=worst, best=best,
                rows=rows, return_on_cash=(worst/cash if cash else None),
                mismatch_break_even=max(0.0, min(1.0, 1-future_cost/quantity))
                if mode == 'Cross-venue YES / NO' else None)
