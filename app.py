"""Renewal Shock: Streamlit app.

Run with:  streamlit run app.py
"""

import numpy as np
import requests
import streamlit as st

from renewal_shock import charts, valet
from renewal_shock.mortgage import renewal_shock, shock_table

st.set_page_config(page_title="Renewal Shock", page_icon="🏠", layout="wide")


@st.cache_data(ttl=6 * 60 * 60, show_spinner="Loading Bank of Canada rates...")
def load_rates():
    return valet.fetch_rates(start_date="2019-01-01")


def latest(rates, name):
    """Most recent value and date for one series."""
    series = rates[rates["series"] == name].sort_values("date")
    last = series.iloc[-1]
    return float(last["value"]), last["date"]


# ---- Data -------------------------------------------------------------------
try:
    rates = load_rates()
except requests.RequestException:
    rates = None
    st.warning(
        "Could not reach the Bank of Canada API, so the renewal rate below "
        "is a manual input for now."
    )

# ---- Inputs -----------------------------------------------------------------
with st.sidebar:
    st.header("Your mortgage")
    principal = st.number_input(
        "Original mortgage amount ($)", 50_000, 5_000_000, 500_000, step=10_000
    )
    original_rate_pct = st.number_input(
        "Original rate (%)", 0.0, 15.0, 2.5, step=0.05, format="%.2f"
    )
    amortization_years = st.slider("Amortization (years)", 10, 30, 25)
    term_years = st.slider("Term (years)", 1, 9, 5)

    st.header("Renewal rate")
    if rates is not None:
        bond_yield, bond_date = latest(rates, "5-year GoC bond yield")
        spread = st.slider(
            "Spread over the 5-year bond yield (points)", 0.0, 3.0, 1.5, step=0.05
        )
        base_rate_pct = bond_yield + spread
        st.caption(
            f"5-year Government of Canada yield was {bond_yield:.2f}% on "
            f"{bond_date:%b %d, %Y}. Base case: {base_rate_pct:.2f}%."
        )
    else:
        base_rate_pct = st.number_input(
            "Renewal rate (%)", 0.0, 15.0, 4.75, step=0.05, format="%.2f"
        )

original_rate = original_rate_pct / 100
base_rate = base_rate_pct / 100

# ---- Headline ---------------------------------------------------------------
st.title("Renewal Shock")
st.caption(
    "How much does a Canadian fixed-rate mortgage payment change when the "
    "term ends and it renews at today's rates?"
)

result = renewal_shock(principal, original_rate, base_rate, amortization_years, term_years)

col1, col2, col3 = st.columns(3)
col1.metric("Payment today", f"${result.old_payment:,.0f}")
col2.metric(
    "After renewal",
    f"${result.new_payment:,.0f}",
    delta=f"{result.change_pct:+.1%}",
    delta_color="inverse",
)
sign = "+" if result.change >= 0 else "-"
col3.metric("Change per month", f"{sign}${abs(result.change):,.0f}")
st.caption(
    f"Balance still owing at renewal: ${result.balance_at_renewal:,.0f}, "
    f"re-amortized over {amortization_years - term_years} years at {base_rate:.2%}."
)

# ---- Scenarios --------------------------------------------------------------
st.subheader("What if rates move before you renew?")
shifts = [-1.0, 0.0, 1.0, 2.0]  # percentage points around the base case
scenario_rates = [max(base_rate + s / 100, 0.0) for s in shifts]
scenarios = shock_table(principal, original_rate, scenario_rates, amortization_years, term_years)

left, right = st.columns(2)
with left:
    st.plotly_chart(charts.scenario_bars(scenarios, result.old_payment), width="stretch")
with right:
    sweep = shock_table(
        principal,
        original_rate,
        list(np.arange(0.01, 0.0901, 0.0025)),
        amortization_years,
        term_years,
    )
    st.plotly_chart(charts.payment_curve(sweep, result.old_payment, base_rate), width="stretch")

with st.expander("Scenario table"):
    st.dataframe(
        scenarios.assign(
            renewal_rate=scenarios["renewal_rate"] * 100,
            change_pct=scenarios["change_pct"] * 100,
        ),
        column_config={
            "renewal_rate": st.column_config.NumberColumn("Renewal rate", format="%.2f%%"),
            "new_payment": st.column_config.NumberColumn("Monthly payment", format="$%.0f"),
            "change": st.column_config.NumberColumn("Change per month", format="$%.0f"),
            "change_pct": st.column_config.NumberColumn("Change", format="%.1f%%"),
        },
        hide_index=True,
    )

# TODO(you): stretch goal 1. Add an income input (or Statistics Canada income
# deciles) and flag the renewal rate where the payment passes ~39% of gross
# income, the usual gross debt service limit.

# ---- Context ----------------------------------------------------------------
if rates is not None:
    st.subheader("Where rates have been")
    st.plotly_chart(charts.rate_history(rates), width="stretch")
    st.caption(
        "Source: Bank of Canada Valet API. Posted rates are the banks' advertised "
        "rates; most borrowers negotiate a lower one."
    )

with st.expander("How the math works"):
    st.markdown(
        """
Canadian fixed-rate mortgages quote a rate **compounded semi-annually**, so the
monthly rate is not the annual rate divided by 12:

`monthly rate = (1 + annual rate / 2) ^ (2 / 12) - 1`

The payment is the standard annuity formula using that monthly rate. At renewal,
the remaining balance is re-amortized over the years left (amortization minus
term) at the new rate.
"""
    )
