from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/day03"
OUT.mkdir(parents=True, exist_ok=True)

# Historical reference values: December 2025
ARPU = 27.91
REPORTED_CHURN = 0.0615
REPORTED_LTV = 423.67

# Illustrative assumptions, not reported company metrics
scenarios = [
    {
        "scenario": "Pessimistic",
        "arpu_usd": ARPU,
        "monthly_churn": 0.08,
        "gross_margin": 0.70,
        "cac_usd": 180
    },
    {
        "scenario": "Base",
        "arpu_usd": ARPU,
        "monthly_churn": REPORTED_CHURN,
        "gross_margin": 0.80,
        "cac_usd": 120
    },
    {
        "scenario": "Optimistic",
        "arpu_usd": ARPU,
        "monthly_churn": 0.04,
        "gross_margin": 0.85,
        "cac_usd": 90
    }
]

df = pd.DataFrame(scenarios)

assert df["monthly_churn"].between(0, 1, inclusive="neither").all()
assert df["gross_margin"].between(0, 1).all()
assert (df["cac_usd"] > 0).all()

df["monthly_retention"] = 1 - df["monthly_churn"]

df["expected_lifetime_months"] = (
    1 / df["monthly_churn"]
)

df["monthly_gross_profit_usd"] = (
    df["arpu_usd"] * df["gross_margin"]
)

df["modeled_ltv_usd"] = (
    df["monthly_gross_profit_usd"]
    / df["monthly_churn"]
)

df["ltv_cac_ratio"] = (
    df["modeled_ltv_usd"] / df["cac_usd"]
)

df["simple_payback_months"] = (
    df["cac_usd"] / df["monthly_gross_profit_usd"]
)

df["target_cac_3x_usd"] = (
    df["modeled_ltv_usd"] / 3
)

df["lifetime_gross_profit_less_cac_usd"] = (
    df["modeled_ltv_usd"] - df["cac_usd"]
)

df["data_type"] = "ILLUSTRATIVE_SCENARIO"

assert np.isfinite(
    df.select_dtypes(include="number")
).all().all()

df.to_csv(
    OUT / "unit_economics_scenarios.csv",
    index=False
)

reference = pd.DataFrame([{
    "month": "2025-12",
    "reported_arpu_usd": ARPU,
    "reported_monthly_churn": REPORTED_CHURN,
    "reported_ltv_usd": REPORTED_LTV,
    "reported_cac_usd": np.nan,
    "reported_gross_margin": np.nan
}])

reference.to_csv(
    OUT / "unit_economics_reference.csv",
    index=False
)

print("UNIT ECONOMICS MODEL: SUCCESS")
print()
print(df[[
    "scenario",
    "modeled_ltv_usd",
    "ltv_cac_ratio",
    "simple_payback_months",
    "target_cac_3x_usd"
]].round(2).to_string(index=False))

print()
print("DATA TYPE: ILLUSTRATIVE SCENARIOS")
print("ACTUAL CAC AND GROSS MARGIN: UNKNOWN")
