# Independent verification worksheet

AI-drafted references, not claims that students completed independent checks. Each teammate should calculate at least one benchmark with a calculator or Excel, without calling pricing.py, compare with the app, record the result and date, and commit the evidence under their own account.

## A: Cross-venue pair (100 sets)
- YES bid 38¢, ask 40¢, coefficient 7%; NO bid 53¢, ask 55¢, coefficient 4%.
- Midpoint cost $39 + $54 = $93; apparent gap $7.
- Ask cost $40 + $55 = $95; gross gap $5; spread drag $2.
- Fees 100 × .07 × .40 × .60 + 100 × .04 × .55 × .45 = $1.68 + $0.99 = $2.67.
- Cash paid $97.67; cash profit $2.33.
- 4% continuous for six months: exp(.02) = 1.020201340026756.
- Carry $97.67 × .020201340026756 = $1.973064879. Economic profit $0.356935121 (0.356935121 cents per set). Presentation used carry on premiums only; implementation uses all upfront cash.
- Settlement mismatch payoffs $0, $100, $100, $200; worst economic profit −$99.643064879, best $100.356935121.
- Adverse mismatch break-even stress probability 0.356935121%. Assumes no favorable mismatch.

## B: Fed complete set
100 sets, asks 40¢, 35¢, 20¢; fees and rate zero. Cost $95; each state pays $100; profit $5. Requires mutually exclusive and exhaustive outcomes.

## C: Nested BTC thresholds
100 sets, asks 55¢ and 42¢; fees and rate zero. Cost $97. BTC ≤ $100k pays $100; $100k < BTC ≤ $105k pays $200; BTC > $105k pays $100. Profits $3, $103, $3. Minimum payoff matters.

## Boundary checks
- Both bids 46¢ and asks 52¢, zero fees/rate: midpoint gap 2¢, executable loss 4¢.
- Both asks 49¢, coefficient 7%, rate zero: gross edge 2¢, fees 3.4986¢, loss 1.4986¢.
- Zero fees/rate: asks totaling $1 yield zero profit. At rT=.02, discounted parity is exp(−.02)=.9801986733067553.
- Fee is zero at ask 0 or 1, and .0175 dollars at ask .5 with coefficient .07. Quantity scales results linearly.
- Reject crossed quotes, out-of-range and non-finite values, negative time/rate, wrong leg count and invalid quantity. Zero upfront cash must not cause division by zero.
- Tolerances: pytest approximate defaults, absolute 1e−7 dollars for carry benchmark, 1e−12 for discounted parity; avoid floating-point noise.

## Actual student verification
| Student/date | Benchmark and independent tool | Independently obtained | App result | Match/notes |
|---|---|---|---|---|
| | | | | |
| | | | | |

AI build environment: 22 pricing tests passed December 7, 2026. Hosted UI and GitHub test run must be checked separately. No separate critic or examiner session has occurred yet.
Colin Michener: Excel Verification (December 7, 2026)

I reproduced the cross-platform arbitrage calculations in Excel using the same hypothetical inputs as the Streamlit app and AI-assisted spreadsheet formulas, without using the Python pricing engine.

Calculation

Excel result ($)

App result ($)

Total payout

100.00

100.00

Premium cost

95.00

95.00

Gross profit

5.00

5.00

YES fees

1.68

1.68

NO fees

0.99

0.99

Upfront cost

97.67

97.67

Cost of carry

1.973065

1.973065

Net economic profit

0.356935

0.356935

Worst-case settlement loss

-99.643065

-99.643065
