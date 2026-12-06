# Changelog

## 2026-12-06

- Added analytic European Black-Scholes Greeks with continuous dividend yield and explicit raw/scaled sensitivity units. Checks include finite differences for calls and puts, parity, a known numerical benchmark, and the pricing PDE.
- Added signed bond portfolio aggregation of market value, duration, convexity, derivative/bump DV01, and exact versus approximate parallel-shift P&L. Near-zero net value preserves dollar risk without reporting unstable normalized duration.
- Added 13 test methods (44 total passing locally), extended the synthetic demo/output, and documented roadmap pair 2.

## 2026-12-05

- Added `black_scholes.py`: European calls and puts with continuous dividend yield, expiry and deterministic-volatility limits; validated by parity, bounds, known values, and an independent CRR tree.
- Added `bond_yield.py`: regular-bond dirty pricing and YTM inversion by bisection in the log discounting base, including negative yields and explicit convergence checks.
- Extended the demo and sample output, documented conventions and numerical limits, and completed roadmap pair 1. The full local suite passes 31 tests.

## Foundation

- Imported and integrated the bond risk and yield-curve tools from the earlier standalone projects.
- Added CRR European and American options with dividend yield, expiry, and zero-volatility handling.
- Added a combined synthetic demo, numerical tests, theory report, and ordered roadmap.
