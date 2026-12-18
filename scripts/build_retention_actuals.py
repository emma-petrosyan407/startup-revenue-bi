from pathlib import Path
from decimal import Decimal
import csv

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
OUT = ROOT / "reports/day03"
OUT.mkdir(parents=True, exist_ok=True)

def read(name):
    with (RAW / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def write(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def rounded(value):
    return value.quantize(Decimal("0.01"))

retention = read("buffer_retention_dashboard.csv")
expected_months = [f"2025-{m:02d}-01" for m in range(8, 13)]
assert [r["month"] for r in retention] == expected_months

result = []
previous_ltv = None
for row in retention:
    churn = Decimal(row["customer_churn_pct"])
    ltv = Decimal(row["ltv_reported_usd"])
    assert Decimal(0) <= churn <= Decimal(100)
    assert ltv > 0
    result.append({
        **row,
        "customer_retention_implied_pct": rounded(100 - churn),
        "ltv_mom_change_pct": (
            rounded((ltv / previous_ltv - 1) * 100)
            if previous_ltv is not None else ""
        )
    })
    previous_ltv = ltv

write("retention_actuals.csv", result)

movements = read("buffer_mrr_movements_dashboard.csv")
assert len(movements) == 1
m = movements[0]
assert m["month"] == "2025-12-01"
positive = ["new_mrr_usd", "expansion_mrr_usd", "reactivation_mrr_usd"]
negative = ["churned_mrr_usd", "contraction_mrr_usd"]
assert all(Decimal(m[k]) >= 0 for k in positive)
assert all(Decimal(m[k]) <= 0 for k in negative)

net_movement = sum(Decimal(m[k]) for k in positive + negative)
dashboard_delta = (
    Decimal(m["closing_mrr_dashboard_usd"])
    - Decimal(m["opening_mrr_dashboard_usd"])
)

shareholders = read("buffer_monthly_reported.csv")
levels = {row["month"]: Decimal(row["mrr_usd"]) for row in shareholders}
assert len(levels) == len(shareholders)
original_delta = levels["2025-12-01"] - levels["2025-11-01"]

dashboard_gap = dashboard_delta - net_movement
original_gap = original_delta - net_movement

write("mrr_movements_reconciliation.csv", [{
    **m,
    "net_movement_usd": rounded(net_movement),
    "dashboard_level_change_usd": rounded(dashboard_delta),
    "dashboard_residual_usd": rounded(dashboard_gap),
    "shareholder_opening_mrr_usd": levels["2025-11-01"],
    "shareholder_closing_mrr_usd": levels["2025-12-01"],
    "shareholder_level_change_usd": rounded(original_delta),
    "cross_source_residual_usd": rounded(original_gap),
    "dashboard_reconciliation_status": (
        "MATCH" if abs(dashboard_gap) <= Decimal("0.01") else "UNRESOLVED_GAP"
    ),
    "cross_source_reconciliation_status": (
        "MATCH" if abs(original_gap) <= Decimal("0.01") else "UNRESOLVED_GAP"
    )
}])

print("RETENTION DATA: SUCCESS")
print("Months:", len(result))
print("December churn:", result[-1]["customer_churn_pct"], "%")
print("December LTV: USD", result[-1]["ltv_reported_usd"])
print("Net MRR movements: USD", rounded(net_movement))
print("Dashboard reconciliation residual: USD", rounded(dashboard_gap))
print("Cross-source reconciliation residual: USD", rounded(original_gap))
print("RECONCILIATION:", "UNRESOLVED_GAPS" if dashboard_gap or original_gap else "MATCH")
print("DAY03 DASHBOARD SUPPLEMENT: SUCCESS")
