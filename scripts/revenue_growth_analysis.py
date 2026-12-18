from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/buffer_monthly_analytics.csv",
    parse_dates=["month"]
)

df = df.sort_values("month").reset_index(drop=True)

effects = pd.read_csv(
    ROOT / "reports/day02/revenue_decomposition.csv",
    parse_dates=["month"]
)

df = df.merge(
    effects[[
        "month",
        "customer_effect_usd",
        "arpu_effect_usd"
    ]],
    on="month",
    validate="one_to_one"
)

# Validate input
assert len(df) == 24
assert df["month"].is_unique
assert (df["customers"] > 0).all()
assert (df["mrr_usd"] > 0).all()

assert df["month"].dt.to_period("M").tolist() == list(
    pd.period_range("2024-01", "2025-12", freq="M")
)

# Identify continuous methodology segments
df["segment"] = (
    df["mrr_definition"]
    .ne(df["mrr_definition"].shift())
    .cumsum()
)

# Comparable growth metrics
metrics = {
    "mrr_usd": "mrr",
    "customers": "customer",
    "arpu_calculated_usd": "arpu"
}

for column, name in metrics.items():

    grouped = df.groupby("segment")[column]

    df[f"{name}_mom_pct"] = (
        grouped.pct_change(fill_method=None) * 100
    )

    df[f"{name}_3m_pct"] = (
        grouped.pct_change(
            periods=3,
            fill_method=None
        ) * 100
    )

# Analysis periods
periods = [
    ("2024", "2024-01-01", "2024-12-01"),
    ("2025 Pre-change", "2025-01-01", "2025-07-01"),
    ("2025 Post-change", "2025-08-01", "2025-12-01")
]

summary = []

for name, start, end in periods:

    part = df.loc[
        df["month"].between(start, end)
    ].copy()

    first = part.iloc[0]
    last = part.iloc[-1]

    n = len(part) - 1

    assert n > 0
    assert part["segment"].nunique() == 1

    # Only changes within period boundaries
    internal = part.iloc[1:]

    mrr_change = last["mrr_usd"] - first["mrr_usd"]

    customer_effect = internal[
        "customer_effect_usd"
    ].sum()

    arpu_effect = internal[
        "arpu_effect_usd"
    ].sum()

    assert np.isclose(
        mrr_change,
        customer_effect + arpu_effect,
        atol=0.01,
        rtol=0
    )

    summary.append({
        "period": name,
        "monthly_intervals": n,
        "mrr_start_usd": first["mrr_usd"],
        "mrr_end_usd": last["mrr_usd"],
        "mrr_change_usd": mrr_change,

        "mrr_growth_pct": (
            last["mrr_usd"] / first["mrr_usd"] - 1
        ) * 100,

        "cmgr_pct": (
            (last["mrr_usd"] / first["mrr_usd"])
            ** (1 / n) - 1
        ) * 100,

        "avg_monthly_growth_pct":
            internal["mrr_mom_pct"].mean(),

        "customer_growth_pct": (
            last["customers"] / first["customers"] - 1
        ) * 100,

        "arpu_growth_pct": (
            last["arpu_calculated_usd"]
            / first["arpu_calculated_usd"] - 1
        ) * 100,

        "customer_effect_usd": customer_effect,
        "arpu_effect_usd": arpu_effect
    })

summary = pd.DataFrame(summary)

# Validate methodology boundary
august = df.loc[df["month"] == "2025-08-01"]

assert august["mrr_mom_pct"].isna().all()
assert august["mrr_3m_pct"].isna().all()

assert df["mrr_mom_pct"].notna().sum() == 22
assert df["mrr_3m_pct"].notna().sum() == 18

# Export
output = ROOT / "reports/day02"

df.to_csv(
    output / "monthly_growth_analysis.csv",
    index=False
)

summary.to_csv(
    output / "growth_period_summary.csv",
    index=False
)

print("REVENUE GROWTH ANALYSIS: SUCCESS")

print("\nPERIOD PERFORMANCE:")
print(summary[[
    "period",
    "mrr_growth_pct",
    "cmgr_pct",
    "customer_growth_pct",
    "arpu_growth_pct"
]].round(2).to_string(index=False))

print("\nGROWTH DRIVERS:")
print(summary[[
    "period",
    "mrr_change_usd",
    "customer_effect_usd",
    "arpu_effect_usd"
]].round(2).to_string(index=False))

print("\nComparable monthly changes:",
      df["mrr_mom_pct"].notna().sum())

print("Comparable 3-month changes:",
      df["mrr_3m_pct"].notna().sum())
