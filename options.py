"""CRR binomial valuation of European and American vanilla options."""
import math


def price_option(spot, strike, maturity, rate, volatility, steps=200, kind="call", american=False, dividend=0):
    """Rates and volatility are annual decimals; maturity is in years."""
    if not all(math.isfinite(x) for x in (spot, strike, maturity, rate, volatility, dividend)):
        raise ValueError("inputs must be finite")
    if spot <= 0 or strike <= 0 or maturity < 0 or volatility < 0:
        raise ValueError("positive spot/strike and nonnegative maturity/volatility required")
    if not isinstance(steps, int) or isinstance(steps, bool) or not 1 <= steps <= 2000:
        raise ValueError("steps must be an integer from 1 to 2000")
    if kind not in ("call", "put"):
        raise ValueError("kind must be call or put")
    sign = 1 if kind == "call" else -1
    def payoff(s):
        return max(sign * (s - strike), 0.0)
    if maturity == 0:
        return payoff(spot)
    dt = maturity / steps
    discount = math.exp(-rate * dt)
    if volatility == 0:
        # Deterministic risk-neutral path; exercise is restricted to tree dates.
        dates = range(steps + 1) if american else [steps]
        return max(math.exp(-rate * i * dt) * payoff(spot * math.exp((rate-dividend)*i*dt)) for i in dates)
    log_up = volatility * math.sqrt(dt)
    up, down = math.exp(log_up), math.exp(-log_up)
    probability = (math.exp((rate - dividend) * dt) - down) / (up - down)
    if not 0 <= probability <= 1:
        raise ValueError("invalid risk-neutral probability; increase steps or review parameters")
    values = [payoff(spot * math.exp((2*j-steps)*log_up)) for j in range(steps+1)]
    for i in range(steps-1, -1, -1):
        values = [discount * ((1-probability)*values[j] + probability*values[j+1]) for j in range(i+1)]
        if american:
            values = [max(value, payoff(spot*math.exp((2*j-i)*log_up))) for j, value in enumerate(values)]
    return values[0]
