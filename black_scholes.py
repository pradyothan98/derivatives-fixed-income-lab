"""European vanilla options with constant continuous rates and dividend yield."""
import math


def black_scholes(spot, strike, maturity, rate, volatility, kind="call", dividend=0):
    """Return price per underlying unit; rates/volatility are annual decimals."""
    if not all(math.isfinite(x) for x in (spot, strike, maturity, rate, volatility, dividend)):
        raise ValueError("inputs must be finite")
    if spot <= 0 or strike <= 0 or maturity < 0 or volatility < 0:
        raise ValueError("positive spot/strike and nonnegative maturity/volatility required")
    if kind not in ("call", "put"):
        raise ValueError("kind must be call or put")
    sign = 1 if kind == "call" else -1
    if maturity == 0:
        return max(sign * (spot - strike), 0.0)
    try:
        asset_pv = spot * math.exp(-dividend * maturity)
        strike_pv = strike * math.exp(-rate * maturity)
        if not all(math.isfinite(x) and x > 0 for x in (asset_pv, strike_pv)):
            raise ValueError("discounted inputs outside floating-point range")
        if volatility == 0:
            return max(sign * (asset_pv - strike_pv), 0.0)
        scale = volatility * math.sqrt(maturity)
        d1 = ((math.log(spot) - math.log(strike)) +
              (rate - dividend + 0.5 * volatility**2) * maturity) / scale
        d2 = d1 - scale
        cdf = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
        price = sign * (asset_pv * cdf(sign*d1) - strike_pv * cdf(sign*d2))
    except (OverflowError, ZeroDivisionError) as error:
        raise ValueError("parameters outside floating-point range") from error
    if not math.isfinite(price):
        raise ValueError("price outside floating-point range")
    return max(price, 0.0)
