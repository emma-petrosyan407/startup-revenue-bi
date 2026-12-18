import copy
from decimal import Decimal
import unittest
from scripts.audit_sources import audit, growth_pct, read_rows

class SourceAuditTests(unittest.TestCase):
    def test_growth(self):
        self.assertEqual(growth_pct(Decimal("110"),Decimal("100")),Decimal("10.0"))

    def test_growth_zero_denominator(self):
        with self.assertRaises(ValueError):
            growth_pct(Decimal("110"),Decimal("0"))

    def test_month_coverage(self):
        rows=read_rows()
        summary, flags=audit(rows)
        self.assertEqual(summary["records"],24)
        self.assertEqual(summary["structural_validation"],"PASS")
        self.assertEqual(summary["annual_2024_monthly_headline_sum_usd"],"211582.04")
        self.assertTrue(any(f["check"]=="annual_net_income_reconciliation" for f in flags))

    def test_duplicate_month_fails(self):
        rows=copy.deepcopy(read_rows())
        rows[1]["month"]=rows[0]["month"]
        with self.assertRaises(ValueError):
            audit(rows)

    def test_definition_break_detected(self):
        _, flags=audit(read_rows())
        self.assertTrue(any(f["month"]=="2025-08-01" and f["check"]=="mrr_definition_break" for f in flags))
        self.assertTrue(any(f["month"]=="2025-08-01" and f["check"]=="mrr_mom_discrepancy_pp" for f in flags))

    def test_missing_field_fails(self):
        rows=read_rows()
        rows[0]["mrr_usd"]=""
        with self.assertRaises(ValueError):
            audit(rows)

if __name__ == "__main__":
    unittest.main()
