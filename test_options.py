import math
import unittest
from options import price_option


class OptionTests(unittest.TestCase):
    def test_put_call_parity_with_dividend(self):
        args = dict(spot=100, strike=105, maturity=1, rate=.04, volatility=.2, dividend=.01)
        call = price_option(**args)
        put = price_option(**args, kind="put")
        self.assertAlmostEqual(call-put, 100*math.exp(-.01)-105*math.exp(-.04), places=9)

    def test_known_european_benchmark(self):
        call = price_option(100, 100, 1, .05, .2, steps=500)
        # Independent Black-Scholes benchmark, S=K=100, r=.05, sigma=.2, T=1.
        self.assertAlmostEqual(call, 10.450583572, delta=.005)

    def test_american_put_dominates_european(self):
        args = dict(spot=80, strike=100, maturity=1, rate=.05, volatility=.2, kind="put")
        self.assertGreaterEqual(price_option(**args, american=True), price_option(**args))
        self.assertGreaterEqual(price_option(**args, american=True), 20)

    def test_nondividend_american_call_equals_european(self):
        args = dict(spot=100, strike=100, maturity=1, rate=.05, volatility=.2)
        self.assertAlmostEqual(price_option(**args, american=True), price_option(**args), places=9)

    def test_expiry_and_zero_volatility(self):
        self.assertEqual(price_option(110, 100, 0, .05, .2), 10)
        self.assertAlmostEqual(price_option(100, 100, 1, .05, 0), 100-100*math.exp(-.05))
        self.assertEqual(price_option(80, 100, 1, .05, 0, kind="put", american=True), 20)

    def test_invalid_inputs(self):
        base = dict(spot=100, strike=100, maturity=1, rate=.05, volatility=.2)
        for change in ({"spot": 0}, {"volatility": -.1}, {"steps": 0}, {"kind": "other"}, {"rate": float("nan")}, {"rate": 5, "steps": 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                price_option(**(base | change))


if __name__ == "__main__":
    unittest.main()
