"""Run all current modules with synthetic inputs."""
import json
from pathlib import Path
from bond_risk import scenario
from curve import bootstrap, load_bonds
from options import price_option

result = {
    "bond_risk": scenario(),
    "yield_curve": bootstrap(load_bonds(Path(__file__).with_name("sample_bonds.csv"))),
    "options": {"european_call": price_option(100,100,1,.05,.2),
                "european_put": price_option(100,100,1,.05,.2,kind="put"),
                "american_put": price_option(100,100,1,.05,.2,kind="put",american=True)},
}
print(json.dumps(result, indent=2, allow_nan=False))
