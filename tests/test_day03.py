import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "day03"


class TestUnitEconomics(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.s = pd.read_csv(
            REPORTS / "unit_economics_scenarios.csv"
        )
        cls.sens = pd.read_csv(
            REPORTS / "unit_economics_sensitivity.csv"
        )
        cls.t = pd.read_csv(
            REPORTS / "unit_economics_thresholds.csv"
        ).iloc[0]

        cls.base = cls.s[
            cls.s["scenario"].str.lower() == "base"
        ].iloc[0]

    def test_scenario_count(self):
        self.assertEqual(len(self.s), 3)

    def test_input_ranges(self):
        self.assertTrue(
            self.s["monthly_churn"].between(
                0, 1, inclusive="neither"
            ).all()
        )
        self.assertTrue(
            self.s["gross_margin"].between(0, 1).all()
        )
        self.assertTrue((self.s["cac_usd"] > 0).all())

    def test_retention(self):
        np.testing.assert_allclose(
            self.s["monthly_retention"],
            1 - self.s["monthly_churn"]
        )

    def test_customer_lifetime(self):
        np.testing.assert_allclose(
            self.s["expected_lifetime_months"],
            1 / self.s["monthly_churn"]
        )

    def test_ltv(self):
        expected = (
            self.s["arpu_usd"]
            * self.s["gross_margin"]
            / self.s["monthly_churn"]
        )
        np.testing.assert_allclose(
            self.s["modeled_ltv_usd"], expected
        )

    def test_ltv_cac(self):
        np.testing.assert_allclose(
            self.s["ltv_cac_ratio"],
            self.s["modeled_ltv_usd"]
            / self.s["cac_usd"]
        )

    def test_simple_payback(self):
        expected = self.s["cac_usd"] / (
            self.s["arpu_usd"]
            * self.s["gross_margin"]
        )
        np.testing.assert_allclose(
            self.s["simple_payback_months"],
            expected
        )

    def test_sensitivity_count(self):
        self.assertEqual(len(self.sens), 63)

    def test_sensitivity_ltv(self):
        expected = (
            self.sens["arpu_usd"]
            * self.sens["gross_margin"]
            / self.sens["monthly_churn"]
        )
        np.testing.assert_allclose(
            self.sens["modeled_ltv_usd"],
            expected
        )

    def test_adjusted_payback(self):
        for _, r in self.sens.iterrows():
            churn = r["monthly_churn"]
            profit = r["arpu_usd"] * r["gross_margin"]
            cac = r["cac_usd"]
            months = r["adjusted_payback_months"]

            if cac >= profit / churn:
                self.assertTrue(
                    pd.isna(months) or np.isinf(months)
                )
                continue

            self.assertTrue(np.isfinite(months))
            self.assertEqual(months, int(months))
            self.assertGreaterEqual(months, 1)

            cumulative = (
                profit * (1 - (1 - churn)**months)
                / churn
            )
            previous = (
                profit * (1 - (1 - churn)**(months - 1))
                / churn
            )

            self.assertGreaterEqual(cumulative + 1e-8, cac)
            self.assertLess(previous, cac + 1e-8)

    def test_business_thresholds(self):
        b = self.base
        target = self.t["target_ltv_cac"]

        self.assertAlmostEqual(
            self.t["max_cac_usd"],
            b["modeled_ltv_usd"] / target
        )

        self.assertAlmostEqual(
            self.t["max_monthly_churn"],
            b["arpu_usd"] * b["gross_margin"]
            / (target * b["cac_usd"])
        )

        self.assertAlmostEqual(
            self.t["min_gross_margin"],
            target * b["cac_usd"]
            * b["monthly_churn"] / b["arpu_usd"]
        )

    def test_scenario_labels(self):
        for df in [self.s, self.sens]:
            self.assertTrue(
                df["data_type"].str.contains(
                    "ILLUSTRATIVE", case=False
                ).all()
            )

    def test_business_memo(self):
        path = REPORTS / "business_recommendations.md"
        self.assertTrue(path.exists())
        self.assertIn("Limitations", path.read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)
