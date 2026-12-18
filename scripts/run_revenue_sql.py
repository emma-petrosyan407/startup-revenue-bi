from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/buffer_monthly_analytics.csv"
)

query = (
    ROOT / "sql/revenue_decomposition.sql"
).read_text(encoding="utf-8")

with sqlite3.connect(":memory:") as conn:
    df.to_sql(
        "buffer_monthly",
        conn,
        index=False,
        if_exists="replace"
    )

    result = pd.read_sql_query(query, conn)

python_result = pd.read_csv(
    ROOT / "reports/day02/revenue_decomposition.csv"
)

assert len(result) == len(python_result) == 24
assert result["month"].is_unique
assert result["month"].equals(python_result["month"])

metrics = [
    "mrr_change_usd",
    "customer_effect_usd",
    "arpu_effect_usd",
    "total_effect_usd",
    "reconciliation_error_usd"
]

for metric in metrics:
    assert np.allclose(
        result[metric],
        python_result[metric],
        atol=0.01,
        rtol=0,
        equal_nan=True
    ), f"Mismatch: {metric}"

result.to_csv(
    ROOT / "reports/day02/revenue_decomposition_sql.csv",
    index=False
)

print("SQL EXECUTION: SUCCESS")
print("PYTHON VS SQL VALIDATION: SUCCESS")
print("Rows:", len(result))
print("Validated metrics:", len(metrics))

print(result[[
    "month",
    "customer_effect_usd",
    "arpu_effect_usd"
]].tail(6).round(2).to_string(index=False))
