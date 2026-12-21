# Renewal Shock

A small web app that shows how much a Canadian fixed-rate mortgage payment changes when the term ends and the loan renews at today's rates.

<!-- TODO(you): add a screenshot or GIF of the app here, and the live link once deployed. -->

## The question

Someone who took a 5-year fixed mortgage when rates were near their lows renews into a very different market. How big is the jump in their monthly payment, and how sensitive is it to where rates go next? Banks run this analysis across their whole mortgage book to estimate credit risk.

## Findings

- A borrower who took a $500,000 mortgage at 2.50% in 2021 and renews at 4.77% sees the monthly payment go from $2,240 to $2,729. That is $489 more each month, or 21.8%. The 4.77% is the 5-year Government of Canada bond yield on December 16, 2026 (3.27%) plus an assumed spread of 1.5 points.
- The starting rate matters a lot. At the same 4.77% renewal rate, a borrower who started at 1.99% pays 27.7% more, and one who started at 2.99% pays 16.6% more.
- The rate nearly doubles, but the payment rises by only about a fifth. Interest was less than half of the original payment (about $1,036 of the first $2,240), and five years of payments have already cut the balance from $500,000 to $423,190.
- For the 2.50% borrower, the payment rises by more than 30% only if the renewal rate is above about 5.6%.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pytest
```

## How it works

| File | What it does |
|---|---|
| `renewal_shock/mortgage.py` | Payment, remaining balance, and renewal calculations |
| `renewal_shock/valet.py` | Downloads rates from the Bank of Canada |
| `renewal_shock/charts.py` | Builds the Plotly charts |
| `app.py` | The Streamlit page that ties it together |
| `tests/` | Checks the math against a published figure and a month-by-month simulation |

**The math.** Canadian fixed-rate mortgages quote a rate compounded semi-annually, so the monthly rate is `(1 + rate/2)^(2/12) - 1`, not `rate/12`. The payment is the standard annuity formula with that monthly rate. At renewal, the remaining balance is re-amortized over the years that are left.

**The renewal rate.** The base case is the latest 5-year Government of Canada bond yield plus a spread you choose, because 5-year fixed mortgage rates are priced off that yield.

## Data

All from the [Bank of Canada Valet API](https://www.bankofcanada.ca/valet/docs), which is free and needs no key.

| Series | Valet ID | Frequency |
|---|---|---|
| Policy rate (target for the overnight rate) | `V39079` | Daily |
| 5-year Government of Canada benchmark bond yield | `BD.CDN.5YR.DQ.YLD` | Daily |
| Posted 5-year conventional mortgage rate | `V80691335` | Weekly |

## Limitations

- Fixed-rate mortgages only. Variable-rate loans compound monthly and behave differently.
- Posted rates are advertised rates. Most borrowers pay less, so the app asks for the actual contract rate instead of looking it up.
- No prepayments, no change of amortization at renewal, no fees.
- The spread over the bond yield is an assumption, not an observed number.

## Roadmap

- [x] Payment and renewal math with tests
- [x] Live rates from the Bank of Canada
- [x] Scenario charts
- [x] Write the Findings section
- [ ] Deploy on Streamlit Community Cloud and link it above
- [ ] Stress test: payment as a share of income, by income decile (Statistics Canada)
- [ ] Variable versus fixed comparison
