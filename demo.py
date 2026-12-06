"""Run all current modules with synthetic inputs."""
import json
from pathlib import Path
from bond_risk import scenario
from curve import bootstrap, load_bonds
from options import price_option
from black_scholes import black_scholes
from bond_yield import bond_price, solve_ytm
from greeks import option_greeks
from portfolio_risk import BondPosition, aggregate_bond_risk

result = {
    "bond_risk": scenario(),
    "yield_curve": bootstrap(load_bonds(Path(__file__).with_name("sample_bonds.csv"))),
    "options": {"european_call": price_option(100,100,1,.05,.2),
                "european_put": price_option(100,100,1,.05,.2,kind="put"),
                "american_put": price_option(100,100,1,.05,.2,kind="put",american=True)},
    "black_scholes": {
        "call": black_scholes(100,100,1,.05,.2,dividend=.02),
        "put": black_scholes(100,100,1,.05,.2,kind="put",dividend=.02),
    },
    "yield_solver": {"target_dirty_price": 95, "nominal_annual_ytm": solve_ytm(95),
                     "repriced_price": bond_price(solve_ytm(95))},
    "option_greeks": option_greeks(100,100,1,.05,.2,dividend=.02),
    "portfolio_bond_risk": aggregate_bond_risk([
        BondPosition(years=2,quantity=60), BondPosition(years=10,quantity=40)
    ], shift_bp=25),
}
print(json.dumps(result, indent=2, allow_nan=False))
