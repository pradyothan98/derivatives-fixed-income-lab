import unittest
from bond_risk import metrics, scenario


class BondTests(unittest.TestCase):
    def test_par_bond(self):
        self.assertAlmostEqual(metrics()["price"], 100)

    def test_zero_duration_and_price(self):
        r = metrics(coupon=0, years=3, ytm=.05)
        self.assertAlmostEqual(r["price"], 100 / 1.025**6)
        self.assertAlmostEqual(r["macaulay_years"], 3)
        self.assertAlmostEqual(r["modified_duration"], 3 / 1.025)

    def test_known_semiannual_example(self):
        r = metrics(coupon=.04, years=2, ytm=.05)
        self.assertAlmostEqual(r["price"], 98.119012895, places=7)
        self.assertAlmostEqual(r["modified_duration"], 1.8940, places=4)

    def test_derivative_matches_bump(self):
        r = metrics()
        self.assertAlmostEqual(r["dv01_exact_bump"], r["dv01_derivative"], places=7)

    def test_convexity_improves_estimate(self):
        for bp in (-100, 100):
            r = scenario(shift_bp=bp)
            self.assertLess(abs(r["duration_convexity_estimated_price"] - r["exact_shifted_price"]),
                            abs(r["duration_estimated_price"] - r["exact_shifted_price"]))

    def test_face_scaling(self):
        self.assertAlmostEqual(metrics(face=1000)["dv01_exact_bump"], 10 * metrics()["dv01_exact_bump"])

    def test_negative_yield(self):
        self.assertGreater(metrics(ytm=-.01)["price"], 100)

    def test_invalid_inputs(self):
        for kwargs in ({"face": 0}, {"coupon": -.1}, {"years": 1.1}, {"ytm": -2}, {"frequency": 3}, {"years": float("nan")}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                metrics(**kwargs)


if __name__ == "__main__":
    unittest.main()
