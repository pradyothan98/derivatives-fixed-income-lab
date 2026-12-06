# Roadmap

The daily cadence targets one derivatives addition and one fixed-income addition. Each is a small usable model or substantive extension, not a new repository or cosmetic commit. Mark a row complete only after code, tests, example, report, and CI agree. Split a large topic into useful independently tested steps.

| Order | Derivatives addition | Fixed-income addition | Status |
| --- | --- | --- | --- |
| 0 | CRR European/American options | Bond risk and curve bootstrap foundation | Complete |
| 1 | Black-Scholes with dividend yield and parity | YTM solver with price round trip | Complete (2026-12-05) |
| 2 | Analytic Greeks checked by finite differences | Portfolio duration and DV01 aggregation | Complete (2026-12-06) |
| 3 | Implied volatility solver with price bounds | Two-bond DV01 hedge and residual shocks |
| 4 | Option payoff and profit strategies | Key-rate DV01 on a supplied curve |
| 5 | Forward/futures fair value and carry | Repo financing, haircut, and funding stress |
| 6 | Seeded Monte Carlo European pricing with uncertainty | Discount-factor interpolation with repricing checks |
| 7 | Delta hedge simulation with discrete rebalancing | Plain-vanilla swap valuation |
| 8 | Variance reduction: antithetic/control variates | Forward-rate agreement valuation |
| 9 | Binomial convergence and early-exercise boundary | Cap/floor pricing using Black's model |
| 10 | Asian option Monte Carlo with validation | Short-rate tree bond pricing |
| 11 | Spread and volatility scenario comparisons | Vasicek zero-coupon bond model |
| 12 | Cross-model validation report | Credit survival/hazard curve basics |

After this queue, choose the next adjacent topic from the local course notes and document its acceptance criteria before implementation. Do not claim a planned module is available. Prefer correctness and integration over volume. If a day's work is blocked, record the specific blocker rather than inventing results.
