"""Price and yield sensitivity of regular option-free fixed-rate bonds."""
import argparse
import json
import math


def metrics(face=100.0, coupon=0.04, years=5.0, ytm=0.04, frequency=2):
    if frequency not in (1, 2, 4, 12):
        raise ValueError("frequency must be 1, 2, 4, or 12")
    if not all(math.isfinite(x) for x in (face, coupon, years, ytm)):
        raise ValueError("inputs must be finite")
    if face <= 0 or coupon < 0 or years <= 0 or 1 + ytm / frequency <= 0:
        raise ValueError("invalid face, coupon, maturity, or yield")
    count = round(years * frequency)
    if count < 1 or not math.isclose(count, years * frequency, abs_tol=1e-9):
        raise ValueError("maturity must contain a whole number of coupon periods")
    cashflows = [face * coupon / frequency] * count
    cashflows[-1] += face
    base = 1 + ytm / frequency
    pvs = [cf / base ** i for i, cf in enumerate(cashflows, 1)]
    price = sum(pvs)
    macaulay = sum(i / frequency * pv for i, pv in enumerate(pvs, 1)) / price
    modified = macaulay / base
    convexity = sum(i * (i + 1) * pv for i, pv in enumerate(pvs, 1)) / (frequency**2 * base**2 * price)
    def price_at(y):
        if 1 + y / frequency <= 0:
            raise ValueError("bumped yield outside discounting domain")
        return sum(cf / (1 + y / frequency) ** i for i, cf in enumerate(cashflows, 1))
    return {"price": price, "macaulay_years": macaulay, "modified_duration": modified,
            "convexity_years_squared": convexity,
            "dv01_exact_bump": (price_at(ytm - 0.0001) - price_at(ytm + 0.0001)) / 2,
            "dv01_derivative": price * modified * 0.0001}


def scenario(face=100, coupon=0.04, years=5, ytm=0.04, frequency=2, shift_bp=100):
    if not math.isfinite(shift_bp):
        raise ValueError("shift must be finite")
    result = metrics(face, coupon, years, ytm, frequency)
    dy = shift_bp * 0.0001
    exact = metrics(face, coupon, years, ytm + dy, frequency)["price"]
    duration = result["price"] * (1 - result["modified_duration"] * dy)
    corrected = duration + 0.5 * result["price"] * result["convexity_years_squared"] * dy**2
    return {**result, "shift_bp": shift_bp, "exact_shifted_price": exact,
            "duration_estimated_price": duration, "duration_convexity_estimated_price": corrected,
            "exact_pnl": exact - result["price"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in (("face", 100), ("coupon", .04), ("years", 5), ("ytm", .04), ("shift-bp", 100)):
        parser.add_argument("--" + name, type=float, default=default)
    parser.add_argument("--frequency", type=int, default=2)
    args = vars(parser.parse_args())
    try:
        print(json.dumps(scenario(**args), indent=2, allow_nan=False))
    except (ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
