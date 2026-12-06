import unittest
from bond_risk import metrics
from bond_yield import bond_price
from portfolio_risk import BondPosition, aggregate_bond_risk


class PortfolioTests(unittest.TestCase):
    def test_single_position_scaling(self):
        p = aggregate_bond_risk([BondPosition(quantity=10)])
        b = metrics()
        self.assertAlmostEqual(p["net_market_value"],10*b["price"])
        self.assertAlmostEqual(p["modified_duration"],b["modified_duration"])
        self.assertAlmostEqual(p["dv01_exact_bump"],10*b["dv01_exact_bump"])

    def test_weighted_duration_and_convexity(self):
        positions = [BondPosition(years=2,quantity=60),BondPosition(years=10,quantity=40)]
        p = aggregate_bond_risk(positions)
        b1,b2 = metrics(years=2),metrics(years=10)
        for key in ("modified_duration","convexity_years_squared"):
            self.assertAlmostEqual(p[key],.6*b1[key]+.4*b2[key])

    def test_signed_dv01_matches_independent_repricing(self):
        positions = [BondPosition(years=2,quantity=100),BondPosition(years=10,quantity=-30)]
        p = aggregate_bond_risk(positions,shift_bp=25)
        def value(shift):
            return sum(x.quantity*bond_price(x.ytm+shift,x.face,x.coupon,x.years,x.frequency) for x in positions)
        self.assertAlmostEqual(p["dv01_exact_bump"],(value(-.0001)-value(.0001))/2,places=9)
        self.assertAlmostEqual(p["exact_pnl"],value(.0025)-value(0),places=9)

    def test_zero_net_retains_dollar_risk(self):
        p = aggregate_bond_risk([BondPosition(years=2),BondPosition(years=10,quantity=-1)])
        self.assertIsNone(p["modified_duration"])
        self.assertIsNone(p["convexity_years_squared"])
        self.assertNotEqual(p["dv01_derivative"],0)

    def test_offset_and_all_zero(self):
        for positions in ([BondPosition(),BondPosition(quantity=-1)], [BondPosition(quantity=0)]):
            p = aggregate_bond_risk(positions,shift_bp=50)
            self.assertAlmostEqual(p["net_market_value"],0)
            self.assertAlmostEqual(p["exact_pnl"],0)
            self.assertAlmostEqual(p["dv01_exact_bump"],0)
            self.assertIsNone(p["modified_duration"])

    def test_convexity_improves_long_portfolio_estimate(self):
        positions = [BondPosition(years=2,quantity=100),BondPosition(years=10,quantity=50)]
        for shift in (-100,100):
            p = aggregate_bond_risk(positions,shift)
            self.assertLess(abs(p["duration_convexity_estimated_pnl"]-p["exact_pnl"]),
                            abs(p["duration_estimated_pnl"]-p["exact_pnl"]))

    def test_invalid_inputs(self):
        for positions in ([], [{}], [BondPosition(quantity=float("nan"))],
                          [BondPosition(frequency=True)], [BondPosition(face=-1)]):
            with self.subTest(positions=positions), self.assertRaises(ValueError):
                aggregate_bond_risk(positions)
        with self.assertRaises(ValueError):
            aggregate_bond_risk([BondPosition()],shift_bp=float("inf"))


if __name__ == "__main__":
    unittest.main()
