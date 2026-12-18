from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/day03"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "data/raw/buffer_monthly_reported.csv"
)

metrics = [
    ("MRR", ["mrr_usd"]),
    ("ARR", ["mrr_usd"]),
    ("ARPU", ["mrr_usd", "customers"]),
    ("Net Customer Growth", ["customers"]),
    ("Customer Churn", ["churned_customers", "customers"]),
    ("Customer Retention", ["churned_customers", "customers"]),
    ("CAC", ["acquisition_cost_usd", "new_customers"]),
    ("Gross Margin", ["revenue_usd", "cogs_usd"]),
    ("LTV", ["mrr_usd", "customers", "gross_margin", "customer_churn_rate"]),
    ("LTV/CAC", ["ltv_usd", "cac_usd"]),
    ("CAC Payback", ["cac_usd", "gross_margin", "mrr_usd", "customers"]),
    ("NRR", ["opening_mrr", "expansion_mrr", "contraction_mrr", "churn_mrr"]),
    ("GRR", ["opening_mrr", "contraction_mrr", "churn_mrr"])
]

rows = []

for metric, required in metrics:
    missing = [
        col for col in required
        if col not in df.columns
    ]

    incomplete = [
        col for col in required
        if col in df.columns and df[col].isna().any()
    ]

    if missing:
        status = "ADDITIONAL DATA REQUIRED"
    elif incomplete:
        status = "PARTIAL"
    else:
        status = "AVAILABLE"

    rows.append({
        "metric": metric,
        "required_fields": ", ".join(required),
        "missing_fields": ", ".join(missing),
        "incomplete_fields": ", ".join(incomplete),
        "status": status
    })

result = pd.DataFrame(rows)

result.to_csv(
    OUT / "metric_availability.csv",
    index=False
)

print("UNIT ECONOMICS DATA AUDIT: SUCCESS")
print()
print(result[["metric", "status"]].to_string(index=False))
print()
print(result["status"].value_counts().to_string())
