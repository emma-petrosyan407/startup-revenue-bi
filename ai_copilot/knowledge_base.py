from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARTS = ROOT / "data" / "marts" / "day05"

METRICS = {
    "MRR": {
        "definition": "Monthly Recurring Revenue",
        "unit": "USD per month",
        "source": "revenue_growth_mart.csv",
        "column": "mrr_usd",
        "dataset": "Buffer",
        "type": "reported"
    },
    "ARR": {
        "definition": "Annualized recurring revenue",
        "formula": "MRR * 12",
        "unit": "USD per year",
        "source": "revenue_growth_mart.csv",
        "column": "arr_usd",
        "dataset": "Buffer",
        "type": "annualized"
    },
    "ARPU": {
        "definition": "Average revenue per customer",
        "formula": "MRR / customers",
        "unit": "USD per month",
        "source": "revenue_growth_mart.csv",
        "column": "arpu_usd",
        "dataset": "Buffer"
    },
    "LTV": {
        "definition": "Modeled customer lifetime value",
        "formula": "ARPU * gross_margin / monthly_churn",
        "unit": "USD",
        "source": "unit_economics_mart.csv",
        "column": "modeled_ltv_usd",
        "type": "scenario"
    },
    "CAC": {
        "definition": "Customer acquisition cost",
        "unit": "USD",
        "source": "unit_economics_mart.csv",
        "column": "cac_usd",
        "type": "scenario assumption"
    },
    "LTV_CAC": {
        "definition": "Lifetime value to acquisition cost",
        "formula": "LTV / CAC",
        "source": "unit_economics_mart.csv",
        "column": "ltv_cac_ratio",
        "type": "scenario"
    },
    "PAYBACK": {
        "definition": "Simple CAC payback period",
        "formula": "CAC / (ARPU * gross_margin)",
        "unit": "months",
        "source": "unit_economics_mart.csv",
        "column": "simple_payback_months",
        "type": "scenario"
    },
    "CHURN": {
        "definition": "Observed customer churn share",
        "source": "customer_metrics_mart.csv",
        "dataset": "Telco",
        "warning": "Not a monthly churn rate"
    },
    "RETENTION_PROFIT": {
        "definition": "Modeled retention campaign profit",
        "formula": "Saved revenue * gross margin - campaign cost",
        "source": "retention_backtest_mart.csv",
        "dataset": "Telco",
        "type": "simulation"
    },
    "RETENTION_ROI": {
        "definition": "Modeled campaign return on investment",
        "formula": "Net profit / campaign cost * 100",
        "unit": "percent",
        "source": "retention_backtest_mart.csv",
        "dataset": "Telco",
        "type": "simulation"
    }
}

BUSINESS_RULES = [
    "Buffer and Telco are independent datasets.",
    "Never combine them as one company.",
    "Never invent missing financial values.",
    "Separate reported metrics from modeled scenarios.",
    "Retention campaign profits are simulated, not realized.",
    "Churn prediction does not establish causal uplift.",
    "Do not compare revenue across incompatible definitions.",
    "A 3x LTV/CAC ratio is a heuristic, not a universal rule.",
    "Always identify the source of numerical claims.",
    "State uncertainty and material assumptions.",
    "Do not calculate ROI when campaign cost is zero."
]


def get_metric_definition(metric):
    key = metric.strip().upper()

    if key not in METRICS:
        raise ValueError(f"Unknown metric: {metric}")

    return METRICS[key].copy()


def validate_sources():
    missing = sorted({
        item["source"]
        for item in METRICS.values()
        if not (MARTS / item["source"]).is_file()
    })

    if missing:
        raise FileNotFoundError(missing)

    return True


# EXTENDED_METRIC_DEFINITIONS

_original_metric_definition = get_metric_definition

_EXTRA_METRICS = {
    "NET_INCOME": {
        "definition": "Accounting profit after expenses.",
        "warning": "Positive net income does not prove positive cash flow."
    },
    "CASH_FLOW": {
        "definition": "Cash inflows minus cash outflows.",
        "warning": "Accounting profit and cash flow are different metrics."
    },
    "CHURN_COVERAGE": {
        "definition": "Share of actual churners included in the targeted group.",
        "warning": "Churn coverage is not prevented churn or causal uplift."
    }
}

def get_metric_definition(metric):
    key = metric.strip().upper().replace(" ", "_")

    if key in _EXTRA_METRICS:
        return {
            "metric": key,
            **_EXTRA_METRICS[key]
        }

    return _original_metric_definition(metric)
