"""Bootstrap a complete regular semiannual curve from coupon-bond prices."""
import argparse
import csv
import json
import math


def bootstrap(bonds):
    """Rows: maturity_years, annual coupon decimal, dirty price per 100."""
    bonds = list(bonds)
    if not bonds:
        raise ValueError("at least one bond is required")
    discounts = []
    results = []
    previous = 1.0
    for index, (maturity, coupon, price) in enumerate(bonds, 1):
        if not all(math.isfinite(v) for v in (maturity, coupon, price)):
            raise ValueError("inputs must be finite")
        if not math.isclose(maturity, index / 2, abs_tol=1e-9) or coupon < 0 or price <= 0:
            raise ValueError("rows must cover 0.5, 1.0, 1.5, ... years with nonnegative coupons and positive prices")
        payment = 100 * coupon / 2
        discount = (price - payment * sum(discounts)) / (100 + payment)
        if not math.isfinite(discount) or discount <= 0:
            raise ValueError("quotes imply a nonpositive discount factor")
        discounts.append(discount)
        repriced = payment * sum(discounts) + 100 * discount
        results.append({"maturity_years": maturity, "discount_factor": discount,
                        "spot_rate_nominal_sa": 2 * (discount ** (-1 / (2 * maturity)) - 1),
                        "par_rate_nominal_sa": 2 * (1 - discount) / sum(discounts),
                        "forward_6m_simple_annualized": 2 * (previous / discount - 1),
                        "input_price": price, "repriced_price": repriced,
                        "repricing_error": repriced - price})
        previous = discount
    return results


def load_bonds(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["maturity_years", "coupon", "dirty_price"]:
            raise ValueError("CSV header must be maturity_years,coupon,dirty_price")
        return [(float(r["maturity_years"]), float(r["coupon"]), float(r["dirty_price"])) for r in reader]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", default="sample_bonds.csv")
    args = parser.parse_args()
    try:
        print(json.dumps(bootstrap(load_bonds(args.csv_path)), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
