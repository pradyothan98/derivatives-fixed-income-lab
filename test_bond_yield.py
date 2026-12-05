import unittest
from bond_yield import bond_price, solve_ytm
from bond_risk import metrics


class YieldTests(unittest.TestCase):
    def test_par_yield(self):
        self.assertAlmostEqual(solve_ytm(100, coupon=.04, years=5), .04, places=10)

    def test_round_trip_independent_pricer(self):
        for frequency in (1, 2, 4, 12):
            for ytm in (-.03, 0, .06, .25):
                args = dict(face=1000, coupon=.035, years=3, frequency=frequency)
                target = metrics(**args, ytm=ytm)["price"]
                recovered = solve_ytm(target, **args)
                self.assertAlmostEqual(recovered, ytm, places=10)
                self.assertAlmostEqual(bond_price(recovered, **args)/target, 1, places=11)

    def test_zero_coupon_closed_form(self):
        expected = 2*((100/80)**(1/6)-1)
        self.assertAlmostEqual(solve_ytm(80, coupon=0, years=3), expected, places=10)

    def test_price_monotonicity_and_face_scaling(self):
        self.assertGreater(bond_price(-.01), bond_price(.05))
        self.assertAlmostEqual(solve_ytm(950, face=1000), solve_ytm(95), places=11)

    def test_invalid_and_nonconvergence(self):
        for change in ({"price": 0}, {"price": float("inf")}, {"years": .7}, {"coupon": -.1},
                       {"frequency": True}, {"relative_price_tolerance": 0}, {"max_iterations": 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                solve_ytm(**({"price": 95} | change))
        with self.assertRaises(ValueError):
            bond_price(-2)


if __name__ == "__main__":
    unittest.main()
