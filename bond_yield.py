"""Dirty-price/YTM inversion for regular option-free fixed-rate bonds."""
import math


def _cashflows(face, coupon, years, frequency):
    if not isinstance(frequency, int) or isinstance(frequency, bool) or frequency not in (1, 2, 4, 12):
        raise ValueError("frequency must be 1, 2, 4, or 12")
    if not all(math.isfinite(x) for x in (face, coupon, years)) or face <= 0 or coupon < 0 or years <= 0:
        raise ValueError("finite positive face/maturity and nonnegative coupon required")
    periods = round(years * frequency)
    if periods < 1 or not math.isclose(periods, years * frequency, rel_tol=0, abs_tol=1e-9):
        raise ValueError("maturity must contain a whole number of coupon periods")
    payment = face * coupon / frequency
    if not math.isfinite(payment) or not math.isfinite(payment + face):
        raise ValueError("cash flows outside floating-point range")
    return [(i, payment + (face if i == periods else 0))
            for i in range(1, periods+1) if payment > 0 or i == periods]


def _log_price(cashflows, log_base):
    # Log-sum-exp avoids overflow near the yield domain boundary.
    terms = [math.log(cf) - i * log_base for i, cf in cashflows]
    largest = max(terms)
    return largest + math.log(sum(math.exp(x-largest) for x in terms))


def bond_price(ytm, face=100, coupon=0.04, years=5, frequency=2):
    """Price at a coupon date; YTM is nominal annual, compounded frequency times."""
    cashflows = _cashflows(face, coupon, years, frequency)
    if not math.isfinite(ytm) or ytm <= -frequency:
        raise ValueError("finite YTM must exceed -frequency")
    try:
        price = math.exp(_log_price(cashflows, math.log1p(ytm/frequency)))
    except OverflowError as error:
        raise ValueError("price outside floating-point range") from error
    if not math.isfinite(price) or price <= 0:
        raise ValueError("price outside floating-point range")
    return price


def solve_ytm(price, face=100, coupon=0.04, years=5, frequency=2,
              relative_price_tolerance=1e-12, max_iterations=200):
    """Solve positive dirty price by bisection in log(1+ytm/frequency).

    The nonnegative cash flows make price strictly decreasing. No fixed yield
    bracket is imposed. Return only after the relative price residual passes.
    """
    cashflows = _cashflows(face, coupon, years, frequency)
    if not math.isfinite(price) or price <= 0:
        raise ValueError("price must be finite and positive")
    if not math.isfinite(relative_price_tolerance) or not 0 < relative_price_tolerance < 1:
        raise ValueError("relative price tolerance must be between 0 and 1")
    if not isinstance(max_iterations, int) or isinstance(max_iterations, bool) or max_iterations < 1:
        raise ValueError("max_iterations must be a positive integer")
    target = math.log(price)
    lower, upper = -1.0, 1.0
    while _log_price(cashflows, lower) < target:
        lower *= 2
    while _log_price(cashflows, upper) > target:
        upper *= 2
    for _ in range(max_iterations):
        midpoint = (lower+upper)/2
        residual = _log_price(cashflows, midpoint) - target
        if abs(residual) <= math.log1p(relative_price_tolerance):
            try:
                ytm = frequency * math.expm1(midpoint)
            except OverflowError as error:
                raise ValueError("yield outside floating-point range") from error
            if not math.isfinite(ytm) or ytm <= -frequency:
                raise ValueError("yield outside representable domain")
            repriced = bond_price(ytm, face, coupon, years, frequency)
            if abs(repriced/price-1) <= relative_price_tolerance:
                return ytm
        if residual > 0:
            lower = midpoint
        else:
            upper = midpoint
    raise ValueError("YTM solver did not converge to the requested price tolerance")
