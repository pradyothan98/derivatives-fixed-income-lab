import math
import unittest
from black_scholes import black_scholes
from greeks import option_greeks


class GreekTests(unittest.TestCase):
    def test_known_nodividend_call(self):
        g = option_greeks(100, 100, 1, .05, .2)
        self.assertAlmostEqual(g["delta"], .6368306511756191)
        self.assertAlmostEqual(g["gamma"], .0187620173458469)
        self.assertAlmostEqual(g["vega_per_unit_volatility"], 37.52403469169379)
        self.assertAlmostEqual(g["theta_per_year"], -6.414027546438197)
        self.assertAlmostEqual(g["rho_per_unit_rate"], 53.232481545376345)

    def test_finite_difference_derivatives(self):
        for kind in ("call", "put"):
            for rate, dividend in ((.05, 0), (-.01, .03)):
                args = dict(spot=103, strike=100, maturity=1.4, rate=rate, volatility=.27,
                            kind=kind, dividend=dividend)
                g = option_greeks(**args)
                def value(**changes):
                    return black_scholes(**(args | changes))
                h = .01
                delta = (value(spot=103+h)-value(spot=103-h))/(2*h)
                gamma = (value(spot=103+h)-2*value()+value(spot=103-h))/h**2
                vega = (value(volatility=.27001)-value(volatility=.26999))/.00002
                rho = (value(rate=rate+.00001)-value(rate=rate-.00001))/.00002
                theta = -(value(maturity=1.40001)-value(maturity=1.39999))/.00002
                for key, expected in (("delta",delta),("gamma",gamma),
                                      ("vega_per_unit_volatility",vega),
                                      ("rho_per_unit_rate",rho),("theta_per_year",theta)):
                    with self.subTest(kind=kind, rate=rate, key=key):
                        self.assertAlmostEqual(g[key], expected, delta=1e-6)

    def test_dividend_pde(self):
        for kind in ("call", "put"):
            g = option_greeks(100, 110, .7, .04, .3, kind, .02)
            lhs = g["theta_per_year"] + .02*100*g["delta"] + .5*.3**2*100**2*g["gamma"]
            self.assertAlmostEqual(lhs, .04*g["price"], places=10)

    def test_put_call_greek_parity(self):
        c = option_greeks(100, 105, 2, .03, .2, dividend=.01)
        p = option_greeks(100, 105, 2, .03, .2, kind="put", dividend=.01)
        self.assertAlmostEqual(c["delta"]-p["delta"], math.exp(-.02))
        self.assertAlmostEqual(c["gamma"], p["gamma"])
        self.assertAlmostEqual(c["vega_per_unit_volatility"], p["vega_per_unit_volatility"])
        self.assertAlmostEqual(c["rho_per_unit_rate"]-p["rho_per_unit_rate"], 210*math.exp(-.06))

    def test_units(self):
        g = option_greeks(100, 100, 1, .05, .2)
        self.assertEqual(g["vega_per_vol_point"], .01*g["vega_per_unit_volatility"])
        self.assertEqual(g["rho_per_rate_bp"], .0001*g["rho_per_unit_rate"])
        self.assertEqual(g["theta_per_day_365"], g["theta_per_year"]/365)

    def test_invalid_and_nonsmooth_inputs(self):
        base = dict(spot=100,strike=100,maturity=1,rate=.05,volatility=.2)
        for change in ({"maturity":0},{"volatility":0},{"volatility":-.1},
                       {"kind":"x"},{"spot":0},{"dividend":float("nan")}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                option_greeks(**(base | change))


if __name__ == "__main__":
    unittest.main()
