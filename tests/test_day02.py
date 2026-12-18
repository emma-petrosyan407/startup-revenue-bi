from pathlib import Path
import unittest
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/day02"


class TestRevenueAnalytics(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(
            OUT / "monthly_growth_analysis.csv"
        )
        cls.bridge = pd.read_csv(
            OUT / "revenue_bridge.csv"
        )
        cls.python = pd.read_csv(
            OUT / "revenue_decomposition.csv"
        )
        cls.sql = pd.read_csv(
            OUT / "revenue_decomposition_sql.csv"
        )

    def test_monthly_coverage(self):
        self.assertEqual(len(self.df), 24)
        self.assertTrue(self.df["month"].is_unique)

    def test_comparable_growth(self):
        self.assertEqual(
            self.df["mrr_mom_pct"].notna().sum(), 22
        )
        self.assertEqual(
            self.df["mrr_3m_pct"].notna().sum(), 18
        )

    def test_methodology_break(self):
        row = self.df.loc[
            self.df["month"] == "2025-08-01"
        ]
        self.assertEqual(len(row), 1)
        self.assertTrue(
            row["mrr_mom_pct"].isna().all()
        )
        self.assertTrue(
            row["customer_effect_usd"].isna().all()
        )

    def test_factor_reconciliation(self):
        valid = self.python["comparable"]

        self.assertTrue(
            np.allclose(
                self.python.loc[valid, "mrr_change_usd"],
                self.python.loc[valid, "total_effect_usd"],
                atol=0.01, rtol=0
            )
        )

    def test_python_sql_consistency(self):
        self.assertTrue(
            self.python["month"].equals(self.sql["month"])
        )

        for metric in [
            "customer_effect_usd",
            "arpu_effect_usd",
            "total_effect_usd"
        ]:
            self.assertTrue(
                np.allclose(
                    self.python[metric],
                    self.sql[metric],
                    atol=0.01,
                    rtol=0,
                    equal_nan=True
                )
            )

    def test_bridge_reconciliation(self):
        self.assertEqual(
            self.bridge["intervals"].sum(), 23
        )

        self.assertAlmostEqual(
            self.bridge["mrr_change_usd"].sum(),
            self.df["mrr_usd"].iloc[-1]
            - self.df["mrr_usd"].iloc[0],
            places=2
        )


if __name__ == "__main__":
    unittest.main()
