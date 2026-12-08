# Prediction Market Arbitrage Analyzer

MSF 8615 Derivatives, Villanova University | David Link and Colin Michener

**Live app:** [Prediction Market Arbitrage Analyzer](https://prediction-market-arbitrage.streamlit.app/)

## The question
Can related binary event contracts generate a positive minimum economic profit after executable prices, transaction fees, financing opportunity cost, and settlement risk? This is an educational scenario analyzer, not a live scanner or trading tool.

## Inputs and outputs
Choose a cross-venue YES/NO pair, exhaustive Fed decision set, or nested BTC thresholds. Enter each bid/ask in cents, a fee coefficient in percent, number of complete sets, annual continuous rate and months to common settlement. Toggle settlement agreement for cross-venue pairs. The app reports midpoint gap, gross executable edge, conditional economic edge per set, dollar cost breakdown, and payoff/cash profit/economic profit for every modeled state. All legs are purchases; no short-sale strategy is modeled.

## Data and privacy
| File | Source | Date | Permission |
|---|---|---|---|
| data/scenarios_2026-12-07.csv | Synthetic examples based on our presentation's illustrative asks and fee coefficients; hypothetical bids demonstrate spread | 2026-12-07, creation date, not a market timestamp | Synthetic data may be published |

No observed prices, live API, private data, licensed data, personal financial inputs or credentials are required. User-entered numbers are hypothetical; do not enter sensitive information. No custom persistent storage or external market-data calls. Streamlit hosting may process ordinary service telemetry. Review repository and screenshots before publication. Do not commit class materials or licensed data. Fee coefficients 7% and 4% are scenario parameters, not verified current venue schedules.

## Method
Conceptual reference: Hull, Options, Futures, and Other Derivatives, 11th ed., Ch. 5 (no-arbitrage and cost of carry); cash-or-nothing binary payoff and payoff replication. The formulas are derived from cash flows.

For each purchased leg i, bid b_i and ask a_i are dollars per $1 contract, f_i is the dimensionless fee coefficient, N is the integer number of complete sets, r is annual continuously compounded rate (decimal), T is years (months/12).

- Midpoint premium M = N × sum((b_i + a_i)/2).
- Executable premium A = N × sum(a_i). Spread drag = A − M; don't subtract it twice.
- Simplified unrounded upfront fee F = N × sum(f_i × a_i × (1 − a_i)).
- Upfront cash C = A + F; foregone interest = C × (exp(rT) − 1).
- State payoff = N × sum(binary payouts). Cash profit = payoff − C. Economic profit = payoff − C × exp(rT).
- Compatible settlement minimum payoff is N dollars for all three strategies. Conditional edge = N − C × exp(rT). Nested contracts may pay 2N; mismatched cross-venue contracts may pay zero.
- Two-state adverse mismatch stress (payout N or zero): break-even mismatch probability = 1 − C × exp(rT)/N when normal edge is positive. No probabilities are estimated.

At positive interest rates, a riskless dollar due at T is worth exp(−rT) today, not exactly $1. Midpoint inconsistencies alone do not establish arbitrage.

## Tests and independent verification
Run python -m pytest -q. See [VERIFICATION.md](VERIFICATION.md) for arithmetic benchmarks, boundaries and the checks students must reproduce independently. The initial app passed automated pricing tests locally and in GitHub Actions. Colin supplied screenshots of the deployed default, settlement mismatch, Fed and Bitcoin scenarios; displayed results were checked against arithmetic by ChatGPT. These checks do not substitute for independent student verification or actual venue agreement. Tolerances are documented.

## How to run
    python -m pip install -r requirements.txt
    python -m pytest -q
    streamlit run app.py

Deploy on Streamlit Community Cloud from main, entry point app.py.

## Limitations
Assumes full execution at asks, binary payout, common settlement time, sufficient depth, no additional costs and no exchange default. Fee rounding, differing fee tiers, partial fills, transfers and disputes are not modeled in detail. Identical settlement is a user assumption, not a verified fact. Stress analysis is not a forecast. Buy-only strategy: negative edge does not rule out all arbitrage. Zero-cost inputs are mathematical boundaries. Midpoints are not physical probabilities.

## AI use
ChatGPT assisted with planning, code, tests and draft documentation. Actual student verification, critic findings and examiner practice must be recorded in AI_LOG.md.

## Team contributions (complete with actual work before submission)
| Member | GitHub username | Contribution and own commit URL |
|---|---|---|
| David Link | Pending | Pending |
| Colin Michener | Cmichener21 | Pending |
