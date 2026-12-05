# Derivatives & Fixed Income Lab

A growing educational quant library connecting fixed-income and derivatives theory to transparent Python models. The project uses synthetic examples and Python's standard library. Start with five working modules, then follow the [roadmap](ROADMAP.md) as new models are added.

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

```python
from black_scholes import black_scholes
from bond_yield import solve_ytm, bond_price

call = black_scholes(100, 100, 1, .05, .2, dividend=.02)  # 9.2270055
ytm = solve_ytm(95, coupon=.04, years=5)                 # 0.05146929
assert abs(bond_price(ytm) - 95) < 1e-8
```

The bond and curve modules extend the foundation of the earlier standalone projects. Those repositories remain available. This repository is the home for future integrated work.

## Learn and contribute

- [REPORT.md](REPORT.md): formulas, assumptions, examples, and limitations.
- [ROADMAP.md](ROADMAP.md): ordered additions and definition of done.
- [CHANGELOG.md](CHANGELOG.md): completed work.
- [CONTRIBUTING.md](CONTRIBUTING.md): tests and review process.
- [DEVELOPMENT.md](DEVELOPMENT.md): continuity instructions for future sessions.

Tests run on pushes and pull requests. Educational models are not production pricing or investment advice. No market feeds or trade execution are included. Keep private financial data and course PDFs out of Git. Original code and documentation are MIT licensed.
