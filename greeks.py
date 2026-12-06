"""Analytic European Black-Scholes Greeks with continuous dividend yield."""
import math
from black_scholes import black_scholes


def option_greeks(spot, strike, maturity, rate, volatility, kind="call", dividend=0):
    """Per underlying unit: theta is calendar-time decay, not dV/dT.

    Raw vega/rho are per 1.0 decimal volatility/rate; scaled outputs are
    per volatility percentage point, rate basis point, and ACT/365 day.
    Requires strictly positive time and volatility: expiry/zero-vol kinks
    have no general finite Greek vector under this interface.
    """
    price = black_scholes(spot, strike, maturity, rate, volatility, kind, dividend)
    if maturity <= 0 or volatility <= 0:
        raise ValueError("Greeks require positive maturity and volatility")
    try:
        root_t = math.sqrt(maturity)
        scale = volatility * root_t
        d1 = (math.log(spot)-math.log(strike) +
              (rate-dividend+volatility**2/2)*maturity) / scale
        d2 = d1-scale
        sign = 1 if kind == "call" else -1
        cdf = lambda x: .5*math.erfc(-x/math.sqrt(2))
        density = math.exp(-d1*d1/2)/math.sqrt(2*math.pi)
        discount_q = math.exp(-dividend*maturity)
        asset_pv = spot*discount_q
        strike_pv = strike*math.exp(-rate*maturity)
        delta = sign*discount_q*cdf(sign*d1)
        gamma = discount_q*density/(spot*scale)
        vega = asset_pv*density*root_t
        theta = (-asset_pv*density*volatility/(2*root_t)
                 - sign*rate*strike_pv*cdf(sign*d2)
                 + sign*dividend*asset_pv*cdf(sign*d1))
        rho = sign*maturity*strike_pv*cdf(sign*d2)
        result = dict(price=price, delta=delta, gamma=gamma,
                      vega_per_unit_volatility=vega, theta_per_year=theta,
                      rho_per_unit_rate=rho, vega_per_vol_point=vega*.01,
                      theta_per_day_365=theta/365, rho_per_rate_bp=rho*.0001)
    except (OverflowError, ZeroDivisionError) as error:
        raise ValueError("Greeks outside floating-point range") from error
    if not all(math.isfinite(v) for v in result.values()):
        raise ValueError("Greeks outside floating-point range")
    return result
