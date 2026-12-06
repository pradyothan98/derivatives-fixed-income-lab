"""Signed aggregation of regular option-free bond risk under parallel yield shifts."""
from dataclasses import dataclass
import math
from bond_risk import metrics
from bond_yield import bond_price


@dataclass(frozen=True)
class BondPosition:
    face: float = 100
    coupon: float = .04
    years: float = 5
    ytm: float = .04
    frequency: int = 2
    quantity: float = 1


def aggregate_bond_risk(positions, shift_bp=0):
    """Quantity multiplies a positive-face bond; negative quantity is short.

    All amounts must share a currency. Each bond's nominal annual yield
    shifts by the same decimal amount. Near-zero net-value normalized
    measures return None; dollar sensitivities remain available.
    """
    positions = list(positions)
    if not positions:
        raise ValueError("at least one position is required")
    if not math.isfinite(shift_bp):
        raise ValueError("shift must be finite")
    totals = dict(net_market_value=0.0, gross_market_value=0.0,
                  dollar_duration=0.0, dollar_convexity=0.0,
                  dv01_exact_bump=0.0, shifted_net_market_value=0.0)
    dy = shift_bp*.0001
    rows = []
    try:
        for pos in positions:
            if not isinstance(pos, BondPosition):
                raise ValueError("positions must be BondPosition objects")
            if not math.isfinite(pos.quantity):
                raise ValueError("quantity must be finite")
            if not isinstance(pos.frequency, int) or isinstance(pos.frequency, bool):
                raise ValueError("frequency must be an integer")
            bond = metrics(pos.face, pos.coupon, pos.years, pos.ytm, pos.frequency)
            value = pos.quantity*bond["price"]
            shifted = pos.quantity*bond_price(pos.ytm+dy, pos.face, pos.coupon, pos.years, pos.frequency)
            totals["net_market_value"] += value
            totals["gross_market_value"] += abs(value)
            totals["dollar_duration"] += value*bond["modified_duration"]
            totals["dollar_convexity"] += value*bond["convexity_years_squared"]
            dv01 = pos.quantity*bond["dv01_exact_bump"]
            totals["dv01_exact_bump"] += dv01
            totals["shifted_net_market_value"] += shifted
            rows.append(dict(quantity=pos.quantity, market_value=value, dv01_exact_bump=dv01))
        if not all(math.isfinite(v) for v in totals.values()):
            raise ValueError("portfolio amounts outside floating-point range")
        net, gross = totals["net_market_value"], totals["gross_market_value"]
        normalizable = gross > 0 and abs(net) > 1e-12*gross
        totals["modified_duration"] = totals["dollar_duration"]/net if normalizable else None
        totals["convexity_years_squared"] = totals["dollar_convexity"]/net if normalizable else None
        totals["dv01_derivative"] = totals["dollar_duration"]*.0001
        totals["duration_estimated_pnl"] = -totals["dollar_duration"]*dy
        totals["duration_convexity_estimated_pnl"] = (
            totals["duration_estimated_pnl"]+.5*totals["dollar_convexity"]*dy*dy)
        totals["exact_pnl"] = totals["shifted_net_market_value"]-net
    except (OverflowError, ZeroDivisionError) as error:
        raise ValueError("portfolio calculation outside floating-point range") from error
    if not all(v is None or math.isfinite(v) for v in totals.values()):
        raise ValueError("portfolio result outside floating-point range")
    return {**totals, "shift_bp": shift_bp, "positions": rows}
