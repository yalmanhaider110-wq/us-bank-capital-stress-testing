import math
import unittest

from analyze import endpoints, income_bridge, read_table
from model import Endpoint, attribute, capital_gap_bounds, scenario


class CapitalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        e = endpoints()
        cls.bank, cls.fed = e["Company"], e["Fed"]

    def test_company_bridge_closes(self):
        changes = sum(float(row["change_bp"]) for row in read_table("company_bridge.csv"))
        start = float(read_table("endpoints.csv")[0]["start_pct"])
        self.assertAlmostEqual(start + changes / 100, self.bank.pct)
        self.assertEqual(changes, -480)

    def test_end_vs_minimum(self):
        self.assertAlmostEqual(self.bank.pct - self.fed.pct, 3.1)
        lows = {r["model"]: float(r["minimum_pct"]) for r in read_table("endpoints.csv")}
        self.assertAlmostEqual(lows["Company"] - lows["Fed"], 3.4)

    def test_substitution_orders(self):
        capital, rwa = attribute(self.bank, self.fed)
        observed = 100 * (self.bank.pct - self.fed.pct)
        for start_rwa in [self.bank.rwa, self.fed.rwa]:
            other_capital = self.bank.capital if start_rwa == self.fed.rwa else self.fed.capital
            n_effect = 10000 * (self.bank.capital - self.fed.capital) / start_rwa
            r_effect = 10000 * other_capital * (1 / self.bank.rwa - 1 / self.fed.rwa)
            self.assertAlmostEqual(n_effect + r_effect, observed)
        self.assertAlmostEqual(capital + rwa, observed)
        self.assertEqual(round(capital), 511)
        self.assertEqual(round(rwa), -201)
        reverse = attribute(self.fed, self.bank)
        self.assertAlmostEqual(reverse[0], -capital)
        self.assertAlmostEqual(reverse[1], -rwa)

    def test_identical_and_fixed_denominator(self):
        self.assertEqual(attribute(self.bank, self.bank), (0, 0))
        numerator, denominator = attribute(Endpoint(12, 40), Endpoint(10, 40))
        self.assertAlmostEqual(numerator, 200)
        self.assertEqual(denominator, 0)

    def test_disclosed_income_totals(self):
        detail = income_bridge()
        for key in ("company_bn", "fed_bn", "company_minus_fed_bn"):
            self.assertAlmostEqual(sum(row[key] for row in detail[:-1]), detail[-1][key])
        self.assertAlmostEqual(detail[-2]["company_minus_fed_bn"], -.1)
        self.assertAlmostEqual(detail[-1]["company_minus_fed_bn"], .889)
        self.assertAlmostEqual(self.bank.capital - self.fed.capital - .889, 1.3951)

    def test_display_precision(self):
        lower, upper = capital_gap_bounds(self.bank, self.fed)
        self.assertAlmostEqual(lower, 2.223)
        self.assertAlmostEqual(upper, 2.3452)

    def test_no_incremental_shock(self):
        for e in [self.bank, self.fed]:
            self.assertAlmostEqual(scenario(e, 0, 0, 12)["cet1_pct"], e.pct)

    def test_boundary_and_both_sides(self):
        loss_to_boundary = self.fed.capital - .12 * self.fed.rwa * 1.1
        self.assertAlmostEqual(loss_to_boundary, .6315)
        self.assertAlmostEqual(scenario(self.fed, loss_to_boundary, 10, 12)["margin_bp"], 0)
        self.assertLess(scenario(self.fed, loss_to_boundary + .01, 10, 12)["margin_bn"], 0)
        self.assertGreater(scenario(self.fed, loss_to_boundary - .01, 10, 12)["margin_bn"], 0)

    def test_rwa_alone_can_breach(self):
        self.assertLess(scenario(self.fed, 0, 25, 12)["margin_bn"], 0)

    def test_common_shock(self):
        for e, expected in [(self.fed, -.3685), (self.bank, 1.1896)]:
            result = scenario(e, 1, 10, 12)
            self.assertAlmostEqual(result["margin_bn"], expected)
            self.assertAlmostEqual(result["margin_bp"], expected / result["rwa_bn"] * 10000)

    def test_invalid_inputs(self):
        for args in [(-1, 0, 12), (0, -100, 12), (0, 0, 0), (0, 0, 101),
                     (math.nan, 0, 12), (0, math.inf, 12)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                scenario(self.fed, *args)
        with self.assertRaises(ValueError):
            Endpoint(12, 0)
