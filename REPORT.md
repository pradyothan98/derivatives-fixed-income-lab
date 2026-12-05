# How the Lab Works

## Architecture

Each model is a small importable module with validated inputs, explicit units, tests, and a synthetic example. `demo.py` runs the current collection. The implementation uses only the Python standard library.

## Fixed income

`bond_risk.metrics` discounts regular cash flows using nominal annual YTM and payment frequency `m`. Price is `sum(CF_i/(1+y/m)^i)`. Macaulay duration is the PV-weighted payment time in years; modified duration divides it by `1+y/m`. Convexity is `sum(i*(i+1)*PV_i)/(m^2*(1+y/m)^2*P)`. Central-bump DV01 is half the price gap at yields `y-0.0001` and `y+0.0001`. The scenario tool compares exact price with `P*(1-D*dy+0.5*C*dy^2)`.

`curve.bootstrap` solves one discount factor per semiannual maturity. If `q` is the coupon per 100 face, `D_k=(P-q*sum(previous discounts))/(100+q)`. Spot rates are `2*(D_k^(-1/k)-1)`, par rates are `2*(1-D_k)/sum(D_1,...,D_k)`, and annualized six-month forwards are `2*(D_(k-1)/D_k-1)`. Repricing residuals measure consistency with the supplied quotes, not economic correctness.

Both modules assume valuation on a coupon date, regular schedules, and no default or embedded options. The curve requires every half-year node, with no interpolation. Negative rates are permitted within the pricing domain. Coupon, yield, and output rates are decimals. A 100 bp shock means a decimal yield change of 0.01.

## Derivatives: CRR binomial model

For `N` steps over `T` years, `dt=T/N`, `u=exp(sigma*sqrt(dt))`, and `d=1/u`. Under a continuous dividend yield `q`, risk-neutral probability is `(exp((r-q)*dt)-d)/(u-d)`. The model rejects probabilities outside [0,1]. Terminal call payoff is `max(S-K,0)`; put payoff is `max(K-S,0)`.

Backward induction discounts the risk-neutral expected next-step value by `exp(-r*dt)`. An American option takes the maximum of continuation and immediate exercise at each node. Rates and dividend yield are continuously compounded annual decimals; volatility is annualized and maturity is in years. With zero volatility, the risk-neutral path is deterministic and the implementation evaluates discounted exercise payoffs directly. At expiry, price equals intrinsic value.

The model uses constant inputs and a recombining tree. It excludes discrete dividends, transaction costs, stochastic volatility, and path dependence. American exercise is approximated on the chosen grid. Runtime is O(N^2), memory O(N), and steps are limited to 2,000. A larger grid improves resolution but convergence may oscillate.

## Reproducible results and checks

The default five-year 4% bond at a 4% yield prices at 100. Raising yield 100 bp gives an exact price near 95.623968. The six-bond synthetic curve recovers generating spot rates from 3% through 4%. The European option example uses S=K=100, T=1, r=5%, sigma=20%; the CRR call approaches the independent Black-Scholes benchmark 10.450583572 as the grid grows. See `sample_output.json` for the default 200-step output.

Tests cover known bond and discount-factor results, invalid inputs, duration/convexity approximation, face scaling, negative rates, put-call parity including dividend yield, American exercise inequalities, expiry, deterministic volatility, and convergence to an independent benchmark. Run `python -m unittest discover -v`.

## Daily addition: 2026-12-05

### European Black-Scholes with dividend yield

`black_scholes.black_scholes` accepts positive spot and strike, years to expiry, continuously compounded annual risk-free rate `r`, annual volatility `sigma`, and continuous dividend yield `q`. Rates and volatility use decimals. It returns the option price per underlying unit and supports European calls and puts only.

For positive time and volatility, `d1 = [ln(S/K)+(r-q+sigma^2/2)*T]/(sigma*sqrt(T))` and `d2=d1-sigma*sqrt(T)`. Call value is `S*exp(-q*T)*N(d1)-K*exp(-r*T)*N(d2)`; put value is `K*exp(-r*T)*N(-d2)-S*exp(-q*T)*N(-d1)`. The normal CDF uses `math.erfc`, avoiding an external dependency. At expiry return intrinsic value; at zero volatility return the positive part of the appropriate difference of discounted asset and strike. Nonfinite and invalid inputs are rejected; extreme discount factors outside the representable range raise `ValueError`.

Example: S=K=100, T=1, r=5%, q=2%, sigma=20% gives call 9.2270055082 and put 6.3300806275. Their difference equals `S*exp(-q*T)-K*exp(-r*T)`. Six test methods cover independent known prices, parity/bounds with negative rates and dividends, CRR agreement within 0.005, expiry/zero-volatility behavior, scale invariance, and invalid inputs.

Assumptions: constant rates, volatility and dividend yield, European exercise, lognormal underlying, frictionless continuous-time model. No discrete dividends, smile calibration, transaction costs, or American exercise. Deep out-of-the-money values may underflow to zero; binary floating point cannot preserve arbitrarily small tail prices.

### Yield-to-maturity solver

`bond_yield.bond_price` and `solve_ytm` use face in currency units, nominal annual coupon and YTM decimals, maturity in years, and payment frequency 1, 2, 4, or 12. The dirty price is valued immediately after a coupon date, so accrued interest is zero. Maturity must have an integer number of payment periods. Coupons are nonnegative and redemption positive; therefore price decreases strictly with yield over `y > -m` and each positive price has a unique mathematical root.

Solve `P=sum(CF_i/(1+y/m)^i)` using `x=log(1+y/m)`. The log-price is computed by log-sum-exp, and the x bracket expands until it contains the target. Bisection returns `y=m*expm1(x)` only when repricing the returned yield passes the requested relative price tolerance (default 1e-12). Exhausting 200 iterations or leaving the representable yield/price domain raises `ValueError`. This tolerance controls relative price error, not a promised number of yield digits. Supported coupon frequencies and regular schedules match the existing risk tool.

Example: face 100, coupon 4%, maturity 5 years, semiannual payments, price 95 gives nominal annual YTM 5.1469293265% and repriced value 95.00000000001. Five test methods cover par yield, zero-coupon analytic yield, 16 independent price round trips across frequencies and yields, price monotonicity/scale invariance, and invalid/nonconvergent inputs.

Limitations: no settlement calendars, odd coupons, accrued interest calculation, credit modeling, or embedded options. YTM is an internal discount rate, not a guaranteed realized return. Very extreme yields can be mathematically valid yet unrepresentable in binary floating point. Large schedules consume linear memory and each bisection step takes linear time.

### Theory references and reproducibility

Concept references: locally supplied `Derivatives_Topic10_Notes.tex`, Black-Scholes formula and dividend-yield adjustment; `FixedIncome_Topic1_Notes_BW.pdf`, PDF pages 35-37, YTM definition, inverse price/yield relationship and numerical inversion. Original materials remain private. Run `python demo.py` to reproduce sample results and `python -m unittest discover -v` for all 31 tests.

## Foundation source mapping

Concepts are informed by locally supplied study materials: `FixedIncome_Topic2_Notes_BW.pdf` (curve languages and bootstrap), `FixedIncome_Topic3_Notes_BW.pdf` (duration, DV01, convexity), and `Derivatives_Topic9_Notes.tex` (risk-neutral pricing, CRR trees, and early exercise). Materials are referenced by topic only and are not redistributed. Examples and code are original to this project; no course endorsement is implied.
