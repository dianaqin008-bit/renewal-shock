# Renewal Shock

A small web app that shows how much a Canadian fixed-rate mortgage payment changes when the term ends and the loan renews at today's rates.

<!-- TODO(you): add a screenshot or GIF of the app here, and the live link once deployed. -->

## The question

Someone who took a 5-year fixed mortgage when rates were near their lows renews into a very different market. How big is the jump in their monthly payment, and how sensitive is it to where rates go next? Banks run this analysis across their whole mortgage book to estimate credit risk.

## Findings

<!-- TODO(you): this section is the point of the project. Replace it with two or
three specific numbers you found, for example the payment change for a typical
2021 borrower, and the renewal rate at which the payment rises by more than 30%. -->

_To be written._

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
- [ ] Write the Findings section
- [ ] Deploy on Streamlit Community Cloud and link it above
- [ ] Stress test: payment as a share of income, by income decile (Statistics Canada)
- [ ] Variable versus fixed comparison
