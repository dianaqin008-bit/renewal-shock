import pytest

from renewal_shock.mortgage import (
    balance_after,
    payment,
    periodic_rate,
    renewal_shock,
    shock_table,
)


def test_periodic_rate_uses_semi_annual_compounding():
    # 6% compounded semi-annually: six monthly periods must grow to 1.03.
    i = periodic_rate(0.06)
    assert (1 + i) ** 6 == pytest.approx(1.03)
    assert i < 0.06 / 12  # lower than the naive monthly rate


def test_payment_matches_published_canadian_figure():
    # $500,000 at 5% over 25 years is $2,908.02 a month on Canadian calculators.
    assert payment(500_000, 0.05, 25) == pytest.approx(2908.02, abs=0.01)


def test_payment_with_zero_rate_is_principal_over_periods():
    assert payment(120_000, 0.0, 10) == pytest.approx(1000.0)


def test_balance_starts_at_principal_and_ends_at_zero():
    assert balance_after(400_000, 0.04, 25, 0) == pytest.approx(400_000)
    assert balance_after(400_000, 0.04, 25, 25) == pytest.approx(0, abs=0.01)


def test_balance_matches_month_by_month_simulation():
    principal, rate, years = 350_000, 0.045, 25
    pmt = payment(principal, rate, years)
    i = periodic_rate(rate)

    balance = principal
    for _ in range(60):  # five years of payments
        balance = balance * (1 + i) - pmt

    assert balance_after(principal, rate, years, 5) == pytest.approx(balance)


def test_renewing_at_the_same_rate_keeps_the_payment():
    result = renewal_shock(500_000, 0.03, 0.03)
    assert result.new_payment == pytest.approx(result.old_payment)
    assert result.change_pct == pytest.approx(0, abs=1e-9)


def test_higher_renewal_rate_raises_the_payment():
    low = renewal_shock(500_000, 0.025, 0.04)
    high = renewal_shock(500_000, 0.025, 0.06)
    assert high.new_payment > low.new_payment > low.old_payment
    assert 0 < low.balance_at_renewal < 500_000


def test_shock_table_has_one_row_per_rate():
    table = shock_table(500_000, 0.025, [0.03, 0.04, 0.05])
    assert list(table["renewal_rate"]) == [0.03, 0.04, 0.05]
    assert table["new_payment"].is_monotonic_increasing


@pytest.mark.parametrize(
    "call",
    [
        lambda: payment(0, 0.05, 25),
        lambda: payment(100_000, -0.01, 25),
        lambda: payment(100_000, 0.05, 0),
        lambda: balance_after(100_000, 0.05, 25, 30),
        lambda: renewal_shock(100_000, 0.05, 0.05, amortization_years=5, term_years=5),
    ],
)
def test_invalid_inputs_raise(call):
    with pytest.raises(ValueError):
        call()
