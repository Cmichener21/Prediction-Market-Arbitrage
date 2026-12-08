from pathlib import Path
import pandas as pd
import streamlit as st
from pricing import Leg, analyze

st.set_page_config(page_title='Prediction Market Arbitrage Analyzer', page_icon='📊', layout='wide')
st.title('Prediction Market Arbitrage Analyzer')
st.caption('MSF 8615 | David Link & Colin Michener | Educational scenario lab')
st.markdown('**Does an apparent pricing gap survive the real costs and risks of a trade?**')
st.info(r'Synthetic examples dated December 7, 2026. No live quotes, trading, or verified exchange fee schedules. All contracts pay \$1 or \$0.')
DATA = Path(__file__).parent / 'data' / 'scenarios_2026-12-07.csv'
@st.cache_data
def load_examples():
    return pd.read_csv(DATA)

examples = load_examples()
with st.sidebar:
    st.header('1 · Choose a pricing rule')
    mode = st.selectbox('Strategy', examples['mode'].unique())
    st.header('2 · Trade assumptions')
    quantity = st.number_input('Number of complete sets', 1, 100000, 100, step=1)
    rate = st.slider('Annual continuous interest rate (%)', 0.0, 20.0, 4.0, 0.25)
    months = st.slider('Months until settlement', 0, 24, 6)
    if mode == 'Cross-venue YES / NO':
        matched = st.checkbox('Assume identical settlement rules', value=True)
        st.caption('Uncheck to stress-test both legs losing or both winning.')
    else:
        matched = True
        st.caption('Assumes same expiry, definitions and compatible binary settlement.')

explanations = {
 'Cross-venue YES / NO': 'Buy YES on one venue and NO on another. Exactly one pays $1 only if the events and settlement rules match.',
 'Complete set: Fed decision': 'Buy Cut, Hold and Hike YES contracts. Exactly one pays $1 if outcomes are mutually exclusive and exhaustive.',
 'Nested Bitcoin thresholds': 'Buy YES above $100k and NO above $105k. At least one pays $1; both pay if BTC finishes above $100k but at or below $105k.'}
st.subheader('Contract quotes')
st.write(explanations[mode].replace("$", r"\$"))
st.caption('Bid and ask in cents per contract. Fee coefficient is a percentage, not a flat percentage of premium. Buying at the ask captures the spread once.')
legs = []
try:
    for i, row in enumerate(examples[examples['mode'] == mode].itertuples(index=False)):
        with st.container(border=True):
            st.markdown('**' + row.label.replace('$', r'\$') + '**')
            a,b,c = st.columns(3)
            bid = a.number_input('Bid (¢)', 0.0, 100.0, float(row.bid_cents), 1.0, key=f'{mode}-{i}-bid')
            ask = b.number_input('Ask (¢)', 0.0, 100.0, float(row.ask_cents), 1.0, key=f'{mode}-{i}-ask')
            fee = c.number_input('Fee coefficient (%)', 0.0, 100.0, float(row.fee_percent), 0.5, key=f'{mode}-{i}-fee')
            legs.append(Leg(row.label, bid/100, ask/100, fee/100))
    r = analyze(legs, mode, int(quantity), rate/100, months/12, matched)
except ValueError as exc:
    st.error(str(exc)); st.stop()

def money(x): return ('$' if x >= 0 else '-$') + f'{abs(x):,.2f}'
def cents(x): return f'{100*x/quantity:+.3f}¢'

st.divider()
st.subheader('Does the edge survive?')
cols = st.columns(4)
cols[0].metric('Midpoint gap / set', cents(r['midpoint_edge']))
cols[1].metric('Gross executable edge / set', cents(r['gross']))
cols[2].metric('Conditional net edge / set', cents(r['conditional_net']))
cols[3].metric('Worst-case economic P&L', money(r['worst']))
if not matched:
    st.warning('Settlement mismatch is possible. The conditional net edge is NOT a guaranteed profit.')
elif r['worst'] > 1e-8:
    st.success('Positive minimum economic profit after modeled costs, conditional on full execution and the assumed settlement rules.')
elif r['worst'] < -1e-8:
    st.warning('No positive guaranteed economic edge for this buy-only strategy after modeled costs.')
else:
    st.info('Break-even after modeled costs; no strictly positive minimum edge.')

left,right = st.columns([1,1])
with left:
    st.subheader('From quoted gap to net edge')
    steps = pd.DataFrame({'Stage':['Midpoint gap','After crossing spread','After fees','After opportunity cost'],
        'Cents per set':[100*x/quantity for x in [r['midpoint_edge'],r['gross'],r['gross']-r['fee'],r['conditional_net']]]})
    st.bar_chart(steps.set_index('Stage'), horizontal=True)
    st.dataframe(pd.DataFrame({'Component':['Premium at asks','Modeled fees','Upfront cash paid','Foregone interest','Future value of cash paid'], 'Total ($)':[r[k] for k in ['premium','fee','cash','carry','future_cost']]}).style.format({'Total ($)':'{:.4f}'}), hide_index=True, use_container_width=True)
with right:
    st.subheader('Settlement scenario analysis')
    df = pd.DataFrame(r['rows'], columns=['Outcome','Payoff ($)','Cash P&L ($)','Economic P&L ($)'])
    st.dataframe(df.style.format({c:'{:.4f}' for c in df.columns[1:]}),hide_index=True,use_container_width=True)
    st.bar_chart(df.set_index('Outcome')['Economic P&L ($)'])
    st.caption('Cash P&L subtracts premiums and fees. Economic P&L also subtracts the foregone interest.')
    if not matched and r['conditional_net'] > 0:
        st.write(f"Adverse mismatch break-even probability: **{100*r['mismatch_break_even']:.3f}%**")
        st.caption(r'Two-state stress assumption: payout \$1 normally and \$0 in an adverse mismatch. Ignores favorable mismatches; not a probability forecast.')

with st.expander('Method, assumptions and limitations'):
    st.markdown(r'''- Midpoint = (bid + ask)/2. Buy at the ask; the bid only estimates spread drag.
- Fee per contract = coefficient × ask × (1 − ask). Fees are unrounded scenario estimates; actual exchange rounding, fee tiers and rules may differ.
- Upfront cash = quantity × sum of asks and fees. Carry = upfront cash × (exp(rT) − 1), where T is months/12.
- Economic profit = terminal payoff − future value of upfront cash. Cash profit excludes carry.
- The conditional edge uses the \$1 minimum payout under matching rules. Scenario analysis allows a \$2 payoff for nested events, or \$0/\$2 when cross-venue settlement disagrees.
- Assumes full execution at displayed asks, no slippage, no withdrawal costs, one common settlement time and binary payout. Does not check liquidity, rules, short sales or live arbitrage. Prices are not physical probabilities.''')
