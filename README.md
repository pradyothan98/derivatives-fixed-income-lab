# Derivatives & Fixed Income Lab

A growing educational quant library connecting fixed-income and derivatives theory to transparent Python models. The project uses synthetic examples and Python's standard library. Start with seven working modules, then follow the [roadmap](ROADMAP.md) as new models are added.

## Run it

Python 3.11+; no API keys or external packages.

```sh
git clone https://github.com/pradyothan98/derivatives-fixed-income-lab.git
cd derivatives-fixed-income-lab
python demo.py
python -m unittest discover -v
```

On Windows, `py` may replace `python`. See [sample_output.json](sample_output.json) for reproducible example results.

## Current modules

| Module | Capabilities | Theory |
| --- | --- | --- |
| [bond_risk.py](bond_risk.py) | Price, Macaulay/modified duration, convexity, DV01, exact and approximate yield shocks | Fixed Income Topic 3 |
| [curve.py](curve.py) | Semiannual bootstrap, discount factors, spot/par/forward rates, repricing | Fixed Income Topic 2 |
| [options.py](options.py) | CRR binomial European/American calls and puts, continuous dividend yield | Derivatives Topic 9 |
| [black_scholes.py](black_scholes.py) | Closed-form European calls/puts with continuous dividend yield, expiry and zero-volatility limits | Derivatives Topic 10 |
| [bond_yield.py](bond_yield.py) | Price-to-YTM inversion with negative yields, relative price tolerance, and round-trip validation | Fixed Income Topic 1 |
| [greeks.py](greeks.py) | Analytic delta, gamma, vega, calendar theta, and rho; explicit raw/scaled units | Derivatives Topic 12 Greeks |
| [portfolio_risk.py](portfolio_risk.py) | Signed bond positions, portfolio duration/convexity/DV01, and parallel-shift P&L | Fixed Income Topic 3 |

```python
from black_scholes import black_scholes
from bond_yield import solve_ytm, bond_price

call = black_scholes(100, 100, 1, .05, .2, dividend=.02)  # 9.2270055
ytm = solve_ytm(95, coupon=.04, years=5)                 # 0.05146929
assert abs(bond_price(ytm) - 95) < 1e-8
```

```python
from greeks import option_greeks
from portfolio_risk import BondPosition, aggregate_bond_risk

greeks = option_greeks(100, 100, 1, .05, .2, dividend=.02)
portfolio = aggregate_bond_risk([
    BondPosition(years=2, quantity=60),
    BondPosition(years=10, quantity=40),
], shift_bp=25)
```

`quantity` is the signed number of bonds of the specified positive face amount; all positions must share a currency. Portfolio duration uses signed market-value weights; a near-zero net market value returns `None` for normalized measures, while dollar risks remain available. Greeks require positive maturity and volatility. Theta uses calendar-time decay; raw vega/rho are per 1.0 decimal change, with separate percentage-point/basis-point outputs. The full suite currently contains 44 tests.

The bond and curve modules extend the foundation of the earlier standalone projects. Those repositories remain available. This repository is the home for future integrated work.

## Learn and contribute

- [REPORT.md](REPORT.md): formulas, assumptions, examples, and limitations.
- [ROADMAP.md](ROADMAP.md): ordered additions and definition of done.
- [CHANGELOG.md](CHANGELOG.md): completed work.
- [CONTRIBUTING.md](CONTRIBUTING.md): tests and review process.
- [DEVELOPMENT.md](DEVELOPMENT.md): continuity instructions for future sessions.

Tests run on pushes and pull requests. Educational models are not production pricing or investment advice. No market feeds or trade execution are included. Keep private financial data and course PDFs out of Git. Original code and documentation are MIT licensed.
