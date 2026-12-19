import math
import pandas as pd

from ai_copilot.knowledge_base import MARTS


def load_mart(filename):
    path = MARTS / filename

    if not path.is_file():
        raise FileNotFoundError(filename)

    return pd.read_csv(path)


def numeric(value):
    result = float(value)

    if not math.isfinite(result):
        raise ValueError("Missing or invalid metric")

    return result


def get_revenue_snapshot(month=None):
    source = "revenue_growth_mart.csv"
    df = load_mart(source)

    df["month"] = pd.to_datetime(
        df["month"], errors="raise"
    ).dt.strftime("%Y-%m")

    df = df.sort_values("month")

    if month is None:
        month = df["month"].iloc[-1]

    selected = df[df["month"] == month]

    if len(selected) != 1:
        raise ValueError(f"Unavailable or duplicate month: {month}")

    row = selected.iloc[0]

    return {
        "dataset": "Buffer",
        "source": source,
        "month": month,
        "mrr_usd": numeric(row["mrr_usd"]),
        "arr_usd": numeric(row["arr_usd"]),
        "customers": int(numeric(row["customers"])),
        "arpu_usd": numeric(row["arpu_usd"]),
        "net_income_usd": numeric(row["net_income_usd"]),
        "mrr_definition": str(row["mrr_definition"])
    }


def get_unit_economics(scenario="Base"):
    source = "unit_economics_mart.csv"
    df = load_mart(source)

    selected = df[
        df["scenario"].str.lower() == scenario.lower()
    ]

    if len(selected) != 1:
        raise ValueError(f"Unknown or duplicate scenario: {scenario}")

    row = selected.iloc[0]

    return {
        "source": source,
        "data_type": "modeled scenario",
        "scenario": str(row["scenario"]),
        "arpu_usd": numeric(row["arpu_usd"]),
        "cac_usd": numeric(row["cac_usd"]),
        "ltv_usd": numeric(row["modeled_ltv_usd"]),
        "ltv_cac_ratio": numeric(row["ltv_cac_ratio"]),
        "payback_months": numeric(row["simple_payback_months"]),
        "gross_margin": numeric(row["gross_margin"]),
        "monthly_churn": numeric(row["monthly_churn"])
    }


def get_retention_strategy(strategy="Profit-Based"):
    source = "retention_backtest_mart.csv"
    df = load_mart(source)

    selected = df[
        df["Strategy"].str.lower() == strategy.lower()
    ]

    if len(selected) != 1:
        raise ValueError(f"Unknown or duplicate strategy: {strategy}")

    row = selected.iloc[0]
    cost = numeric(row["Campaign cost"])

    return {
        "dataset": "Telco",
        "source": source,
        "data_type": "historical simulation",
        "strategy": str(row["Strategy"]),
        "targeted_customers": int(row["Targeted customers"]),
        "campaign_cost_usd": cost,
        "simulated_profit_usd": numeric(row["Simulated net profit"]),
        "simulated_roi_pct": (
            numeric(row["Simulated ROI (%)"])
            if cost > 0 else None
        ),
        "churn_coverage_pct": numeric(row["Churn coverage (%)"])
    }
