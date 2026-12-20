"""Canadian fixed-rate mortgage math.

Rates are decimals everywhere in this module (5% is 0.05).

The one Canadian quirk: by law, fixed-rate mortgages quote a rate that is
compounded semi-annually, even though payments are monthly. So the monthly
rate is NOT annual_rate / 12. See `periodic_rate`.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

COMPOUNDING_PER_YEAR = 2  # semi-annual, the Canadian convention for fixed rates
PAYMENTS_PER_YEAR = 12


def periodic_rate(
    annual_rate: float,
    payments_per_year: int = PAYMENTS_PER_YEAR,
    compounding_per_year: int = COMPOUNDING_PER_YEAR,
) -> float:
    """Interest rate per payment period that matches the quoted annual rate.

    Example: 6% compounded semi-annually is 3% per half-year. The monthly rate
    i must grow to the same amount over six months: (1 + i)^6 = 1.03.
    """
    if annual_rate < 0:
        raise ValueError("annual_rate cannot be negative")
    return (1 + annual_rate / compounding_per_year) ** (
        compounding_per_year / payments_per_year
    ) - 1


def payment(
    principal: float,
    annual_rate: float,
    amortization_years: float,
    payments_per_year: int = PAYMENTS_PER_YEAR,
) -> float:
    """Level payment that pays the loan off over the amortization period."""
    if principal <= 0:
        raise ValueError("principal must be positive")
    n = round(amortization_years * payments_per_year)
    if n <= 0:
        raise ValueError("amortization_years must be positive")

    i = periodic_rate(annual_rate, payments_per_year)
    if i == 0:
        return principal / n
    return principal * i / (1 - (1 + i) ** -n)


def balance_after(
    principal: float,
    annual_rate: float,
    amortization_years: float,
    years_elapsed: float,
    payments_per_year: int = PAYMENTS_PER_YEAR,
) -> float:
    """Outstanding balance after `years_elapsed` years of regular payments."""
    if not 0 <= years_elapsed <= amortization_years:
        raise ValueError("years_elapsed must be between 0 and amortization_years")

    k = round(years_elapsed * payments_per_year)
    pmt = payment(principal, annual_rate, amortization_years, payments_per_year)
    i = periodic_rate(annual_rate, payments_per_year)
    if i == 0:
        return principal - pmt * k
    growth = (1 + i) ** k
    return principal * growth - pmt * (growth - 1) / i


@dataclass(frozen=True)
class RenewalResult:
    """What happens to the monthly payment when the term ends."""

    old_payment: float
    balance_at_renewal: float
    new_payment: float

    @property
    def change(self) -> float:
        """Dollar change in the monthly payment."""
        return self.new_payment - self.old_payment

    @property
    def change_pct(self) -> float:
        """Change as a fraction of the old payment (0.25 means +25%)."""
        return self.change / self.old_payment


def renewal_shock(
    principal: float,
    original_rate: float,
    renewal_rate: float,
    amortization_years: float = 25,
    term_years: float = 5,
) -> RenewalResult:
    """Payment before and after renewing at a new rate.

    At renewal the remaining balance is re-amortized over the years that are
    left (amortization_years - term_years), which is what lenders do by default.
    """
    if not 0 < term_years < amortization_years:
        raise ValueError("term_years must be between 0 and amortization_years")

    old_payment = payment(principal, original_rate, amortization_years)
    balance = balance_after(principal, original_rate, amortization_years, term_years)
    new_payment = payment(balance, renewal_rate, amortization_years - term_years)
    return RenewalResult(old_payment, balance, new_payment)


def shock_table(
    principal: float,
    original_rate: float,
    renewal_rates: list[float],
    amortization_years: float = 25,
    term_years: float = 5,
) -> pd.DataFrame:
    """One row per renewal rate: the new payment and how much it changed."""
    rows = []
    for rate in renewal_rates:
        result = renewal_shock(
            principal, original_rate, rate, amortization_years, term_years
        )
        rows.append(
            {
                "renewal_rate": rate,
                "new_payment": result.new_payment,
                "change": result.change,
                "change_pct": result.change_pct,
            }
        )
    return pd.DataFrame(rows)


# TODO(you): stretch goals that belong in this file
#   - variable-rate mortgages (monthly compounding, payment or amortization floats)
#   - accelerated bi-weekly payments
#   - a debt-service ratio: new_payment / monthly income, by income decile
