import tempfile
import unittest
from pathlib import Path
from curve import bootstrap, load_bonds


class CurveTests(unittest.TestCase):
    def test_known_discount_factors(self):
        result = bootstrap([(0.5, .04, 99.96), (1, .05, 100.85)])
        self.assertAlmostEqual(result[0]["discount_factor"], .98)
        self.assertAlmostEqual(result[1]["discount_factor"], .96)
        self.assertAlmostEqual(result[1]["forward_6m_simple_annualized"], 2 * (.98 / .96 - 1))

    def test_flat_par_curve(self):
        for i, row in enumerate(bootstrap([(i / 2, .04, 100) for i in range(1, 7)]), 1):
            self.assertAlmostEqual(row["discount_factor"], 1.02**-i)
            self.assertAlmostEqual(row["spot_rate_nominal_sa"], .04)
            self.assertAlmostEqual(row["par_rate_nominal_sa"], .04)
            self.assertAlmostEqual(row["forward_6m_simple_annualized"], .04)
            self.assertAlmostEqual(row["repricing_error"], 0)

    def test_zero_coupon(self):
        self.assertAlmostEqual(bootstrap([(.5, 0, 98)])[0]["discount_factor"], .98)

    def test_negative_rates_are_allowed(self):
        self.assertLess(bootstrap([(.5, 0, 101)])[0]["spot_rate_nominal_sa"], 0)

    def test_invalid_quotes_and_grid(self):
        for rows in ([], [(1, .04, 100)], [(.5, -.01, 100)], [(.5, .04, float("nan"))],
                     [(.5, .04, 100), (1, 10, 1)], [(.5, .04, 100), (.5, .04, 100)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                bootstrap(rows)

    def test_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bonds.csv"
            path.write_text("maturity_years,coupon,dirty_price\n0.5,0.04,100\n", encoding="utf-8")
            self.assertEqual(load_bonds(path), [(.5, .04, 100)])
            path.write_text("maturity,coupon,price\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_bonds(path)


if __name__ == "__main__":
    unittest.main()
