from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/buffer_monthly_analytics.csv",
    parse_dates=["month"]
)

df = df.sort_values("month").reset_index(drop=True)

# Validate monthly coverage
assert len(df) == 24
assert df["month"].is_unique
assert df["month"].dt.to_period("M").tolist() == list(
    pd.period_range("2024-01", "2025-12", freq="M")
)

# Previous month values
df["customers_prev"] = df["customers"].shift(1)
df["arpu_prev"] = df["arpu_calculated_usd"].shift(1)
df["mrr_prev"] = df["mrr_usd"].shift(1)

# Comparable periods
valid = (
    df["mrr_definition"].eq(
        df["mrr_definition"].shift(1)
    )
    & df["mrr_prev"].notna()
)

df["comparable"] = valid

# Actual MRR change
df["mrr_change_usd"] = (
    df["mrr_usd"] - df["mrr_prev"]
)

# Customer base effect
df["customer_effect_usd"] = (
    (df["customers"] - df["customers_prev"])
    * (df["arpu_calculated_usd"] + df["arpu_prev"])
    / 2
).where(valid)

# ARPU effect
df["arpu_effect_usd"] = (
    (df["arpu_calculated_usd"] - df["arpu_prev"])
    * (df["customers"] + df["customers_prev"])
    / 2
).where(valid)

# Reconciliation
df["total_effect_usd"] = (
    df["customer_effect_usd"] + df["arpu_effect_usd"]
)

df["reconciliation_error_usd"] = (
    df["mrr_change_usd"] - df["total_effect_usd"]
).where(valid)

assert np.allclose(
    df.loc[valid, "mrr_change_usd"],
    df.loc[valid, "total_effect_usd"],
    atol=0.01,
    rtol=0
)

assert valid.sum() == 22

# Export results
columns = [
    "month",
    "mrr_usd",
    "customers",
    "arpu_calculated_usd",
    "comparable",
    "mrr_change_usd",
    "customer_effect_usd",
    "arpu_effect_usd",
    "total_effect_usd",
    "reconciliation_error_usd"
]

result = df[columns]

output = ROOT / "reports/day02/revenue_decomposition.csv"
result.to_csv(output, index=False)

print("REVENUE DECOMPOSITION: SUCCESS")
print("Comparable periods:", valid.sum())
print("Excluded periods:", (~valid).sum())

print("Maximum reconciliation error:",
      df["reconciliation_error_usd"].abs().max())

print("\nLATEST RESULTS:")
print(result[[
    "month",
    "mrr_change_usd",
    "customer_effect_usd",
    "arpu_effect_usd"
]].tail(6).round(2).to_string(index=False))
