# Changelog

## 2026-12-05

- Added `black_scholes.py`: European calls and puts with continuous dividend yield, expiry and deterministic-volatility limits; validated by parity, bounds, known values, and an independent CRR tree.
- Added `bond_yield.py`: regular-bond dirty pricing and YTM inversion by bisection in the log discounting base, including negative yields and explicit convergence checks.
- Extended the demo and sample output, documented conventions and numerical limits, and completed roadmap pair 1. The full local suite passes 31 tests.

## Foundation

- Imported and integrated the bond risk and yield-curve tools from the earlier standalone projects.
- Added CRR European and American options with dividend yield, expiry, and zero-volatility handling.
- Added a combined synthetic demo, numerical tests, theory report, and ordered roadmap.
