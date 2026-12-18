from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "data/raw/buffer_monthly_reported.csv"
OUTPUT = ROOT / "data/processed/buffer_monthly_analytics.csv"

# 1. Load source data
df = pd.read_csv(SOURCE)

# 2. Prepare dates
df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month").reset_index(drop=True)

# 3. Validate data
assert len(df) == 24
assert df["month"].is_unique
assert df["mrr_usd"].gt(0).all()
assert df["customers"].gt(0).all()

# 4. Calculate revenue metrics
df["arr_calculated_usd"] = df["mrr_usd"] * 12

df["arpu_calculated_usd"] = (
    df["mrr_usd"] / df["customers"]
)

# 5. Identify methodology changes
df["definition_break"] = (
    df["mrr_definition"] != df["mrr_definition"].shift(1)
)
df.loc[0, "definition_break"] = False

# 6. Calculate monthly growth
df["mrr_mom_calculated_pct"] = (
    df["mrr_usd"].pct_change(fill_method=None) * 100
)

df["mrr_mom_comparable_pct"] = (
    df["mrr_mom_calculated_pct"].mask(df["definition_break"])
)

# 7. Calculate annual growth
same_definition = (
    df["mrr_definition"] == df["mrr_definition"].shift(12)
)

df["mrr_yoy_comparable_pct"] = (
    df["mrr_usd"].pct_change(periods=12, fill_method=None)
    * 100
).where(same_definition)

# 8. Calculate customer growth
df["customer_mom_comparable_pct"] = (
    df["customers"].pct_change(fill_method=None) * 100
).mask(df["definition_break"])

# 9. Calculate financial metrics
df["cash_change_usd"] = df["bank_balance_usd"].diff()

df["profit_per_employee_usd"] = (
    df["net_income_usd"] / df["team_size"].where(df["team_size"] > 0)
)

# 10. Export analytical dataset
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT, index=False)

print("ANALYTICAL DATASET: SUCCESS")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Definition breaks:", df["definition_break"].sum())

print(df[[
    "month",
    "mrr_usd",
    "arr_calculated_usd",
    "arpu_calculated_usd",
    "mrr_mom_comparable_pct"
]].tail(6).to_string(index=False))
