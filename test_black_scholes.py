import math
import unittest
from black_scholes import black_scholes
from options import price_option


class BlackScholesTests(unittest.TestCase):
    def test_known_prices(self):
        self.assertAlmostEqual(black_scholes(100, 100, 1, .05, .2), 10.450583572185565, places=10)
        self.assertAlmostEqual(black_scholes(100, 100, 1, .05, .2, kind="put"), 5.573526022256971, places=10)

    def test_dividend_parity_and_bounds(self):
        for rate in (-.02, .05):
            for dividend in (0, .03):
                c = black_scholes(110, 100, 2, rate, .25, dividend=dividend)
                p = black_scholes(110, 100, 2, rate, .25, kind="put", dividend=dividend)
                s, k = 110*math.exp(-dividend*2), 100*math.exp(-rate*2)
                self.assertAlmostEqual(c-p, s-k, places=10)
                self.assertTrue(max(s-k, 0) <= c <= s)
                self.assertTrue(max(k-s, 0) <= p <= k)

    def test_dividend_price_matches_independent_tree(self):
        for kind in ("call", "put"):
            bsm = black_scholes(100, 105, 1.5, .04, .25, kind=kind, dividend=.02)
            tree = price_option(100, 105, 1.5, .04, .25, steps=1000, kind=kind, dividend=.02)
            self.assertAlmostEqual(bsm, tree, delta=.005)

    def test_expiry_and_deterministic_limit(self):
        self.assertEqual(black_scholes(90, 100, 0, .03, .2, kind="put"), 10)
        expected = max(100*math.exp(-.02)-100*math.exp(-.05), 0)
        self.assertAlmostEqual(black_scholes(100, 100, 1, .05, 0, dividend=.02), expected)
        self.assertAlmostEqual(black_scholes(100, 100, 1, .05, 1e-8, dividend=.02), expected)

    def test_homogeneity(self):
        self.assertAlmostEqual(black_scholes(1000, 1100, 1, .05, .2),
                               10*black_scholes(100, 110, 1, .05, .2))

    def test_reject_invalid_inputs(self):
        base = dict(spot=100, strike=100, maturity=1, rate=.05, volatility=.2)
        for change in ({"spot": 0}, {"strike": -1}, {"maturity": -1}, {"volatility": -.1},
                       {"dividend": float("nan")}, {"kind": "invalid"}, {"rate": -1e6}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                black_scholes(**(base | change))


if __name__ == "__main__":
    unittest.main()
