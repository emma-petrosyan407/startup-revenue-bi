from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "reports/day02/monthly_growth_analysis.csv",
    parse_dates=["month"]
).sort_values("month")

assert df["month"].dt.to_period("M").tolist() == list(
    pd.period_range("2024-01", "2025-12", freq="M")
)

periods = [
    ("2024", "2024-01-01", "2024-12-01"),
    ("Year transition", "2024-12-01", "2025-01-01"),
    ("2025 Pre-change", "2025-01-01", "2025-07-01"),
    ("Methodology boundary", "2025-07-01", "2025-08-01"),
    ("2025 Post-change", "2025-08-01", "2025-12-01")
]

rows = []

for name, start, end in periods:

    part = df.loc[
        df["month"].between(start, end)
    ]

    first = part.iloc[0]
    last = part.iloc[-1]
    internal = part.iloc[1:]

    change = last["mrr_usd"] - first["mrr_usd"]
    comparable = part["segment"].nunique() == 1

    if comparable:
        assert internal[[
            "customer_effect_usd",
            "arpu_effect_usd"
        ]].notna().all().all()

        customer = internal["customer_effect_usd"].sum()
        arpu = internal["arpu_effect_usd"].sum()

        assert np.isclose(
            change, customer + arpu,
            atol=0.01, rtol=0
        )
    else:
        customer = np.nan
        arpu = np.nan

    rows.append({
        "period": name,
        "start_month": start,
        "end_month": end,
        "intervals": len(internal),
        "comparable": comparable,
        "mrr_change_usd": change,
        "customer_effect_usd": customer,
        "arpu_effect_usd": arpu
    })

bridge = pd.DataFrame(rows)

total_change = (
    df["mrr_usd"].iloc[-1]
    - df["mrr_usd"].iloc[0]
)

assert bridge["intervals"].sum() == 23
assert bridge.loc[
    bridge["comparable"], "intervals"
].sum() == 22

assert np.isclose(
    bridge["mrr_change_usd"].sum(),
    total_change,
    atol=0.01, rtol=0
)

bridge.to_csv(
    ROOT / "reports/day02/revenue_bridge.csv",
    index=False
)

print("REVENUE BRIDGE: SUCCESS")
print("Total monthly intervals: 23")
print("Comparable intervals: 22")
print("Reported MRR change:", total_change)

print(bridge.to_string(
    index=False,
    float_format=lambda x: f"{x:,.2f}"
))
