import math


def check_close(name, actual, expected, tolerance=0.01):
    passed = math.isclose(
        actual,
        expected,
        rel_tol=0,
        abs_tol=tolerance
    )

    return {
        "check": name,
        "actual": actual,
        "expected": expected,
        "passed": passed
    }


def validate_revenue(data):
    if data["customers"] <= 0 or data["mrr_usd"] < 0:
        raise ValueError("Invalid revenue inputs")

    return [
        check_close(
            "ARR consistency",
            data["arr_usd"],
            data["mrr_usd"] * 12
        ),
        check_close(
            "ARPU consistency",
            data["arpu_usd"],
            data["mrr_usd"] / data["customers"]
        )
    ]


def validate_unit_economics(data):
    arpu = data["arpu_usd"]
    margin = data["gross_margin"]
    churn = data["monthly_churn"]
    cac = data["cac_usd"]

    if not (
        arpu > 0 and cac > 0
        and 0 < margin <= 1
        and 0 < churn <= 1
    ):
        raise ValueError("Invalid unit economics inputs")

    ltv = arpu * margin / churn

    return [
        check_close(
            "LTV consistency",
            data["ltv_usd"],
            ltv
        ),
        check_close(
            "LTV/CAC consistency",
            data["ltv_cac_ratio"],
            ltv / cac
        ),
        check_close(
            "Payback consistency",
            data["payback_months"],
            cac / (arpu * margin)
        )
    ]


def validate_retention(data):
    cost = data["campaign_cost_usd"]
    profit = data["simulated_profit_usd"]

    if cost < 0 or data["targeted_customers"] < 0:
        raise ValueError("Invalid campaign inputs")

    if cost == 0:
        return [{
            "check": "Undefined ROI at zero cost",
            "actual": data["simulated_roi_pct"],
            "expected": None,
            "passed": data["simulated_roi_pct"] is None
        }]

    return [
        check_close(
            "Retention ROI consistency",
            data["simulated_roi_pct"],
            profit / cost * 100
        )
    ]


def require_valid(checks):
    failed = [
        item["check"]
        for item in checks
        if not item["passed"]
    ]

    if failed:
        raise ValueError(
            f"Financial validation failed: {failed}"
        )

    return True
