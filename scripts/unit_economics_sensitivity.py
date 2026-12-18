from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/day03"
FIG = ROOT / "reports/figures/day03"

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

scenarios = pd.read_csv(
    OUT / "unit_economics_scenarios.csv"
)

base = scenarios.loc[
    scenarios["scenario"] == "Base"
].iloc[0]

ARPU = float(base["arpu_usd"])
MARGIN = float(base["gross_margin"])

churn_values = [
    0.02, 0.03, 0.04, 0.05,
    0.0615, 0.07, 0.08, 0.09, 0.10
]

cac_values = [60, 90, 120, 150, 180, 210, 240]

TARGET = 3.0

def adjusted_payback(arpu, margin, churn, cac):
    monthly_gp = arpu * margin
    ltv = monthly_gp / churn

    if cac >= ltv:
        return np.nan

    months = (
        np.log1p(-cac / ltv)
        / np.log1p(-churn)
    )

    return int(np.ceil(months))


rows = []

for churn in churn_values:
    for cac in cac_values:

        ltv = ARPU * MARGIN / churn
        ratio = ltv / cac

        rows.append({
            "arpu_usd": ARPU,
            "gross_margin": MARGIN,
            "monthly_churn": churn,
            "cac_usd": cac,
            "modeled_ltv_usd": ltv,
            "ltv_cac_ratio": ratio,
            "target_cac_usd": ltv / TARGET,
            "adjusted_payback_months":
                adjusted_payback(
                    ARPU, MARGIN, churn, cac
                ),
            "target_achieved": ratio >= TARGET,
            "data_type": "ILLUSTRATIVE_SCENARIO"
        })

df = pd.DataFrame(rows)

df.to_csv(
    OUT / "unit_economics_sensitivity.csv",
    index=False
)

matrix = df.pivot(
    index="monthly_churn",
    columns="cac_usd",
    values="ltv_cac_ratio"
)

matrix.to_csv(
    OUT / "ltv_cac_sensitivity_matrix.csv"
)

# Churn-adjusted payback for the three scenarios

scenarios["adjusted_payback_months"] = (
    scenarios.apply(
        lambda r: adjusted_payback(
            r["arpu_usd"],
            r["gross_margin"],
            r["monthly_churn"],
            r["cac_usd"]
        ),
        axis=1
    )
)

scenarios.to_csv(
    OUT / "unit_economics_adjusted_payback.csv",
    index=False
)

# Sensitivity heatmap

cmap = ListedColormap([
    "#F2B9B9",
    "#F5E1A5",
    "#B7DFC7"
])

norm = BoundaryNorm(
    [0, 1, 3, np.inf],
    cmap.N
)

fig, ax = plt.subplots(figsize=(11, 7))

ax.imshow(
    matrix.values,
    cmap=cmap,
    norm=norm,
    aspect="auto"
)

ax.set_xticks(range(len(matrix.columns)))
ax.set_xticklabels(
    [f"${x}" for x in matrix.columns]
)

ax.set_yticks(range(len(matrix.index)))
ax.set_yticklabels(
    [f"{x:.2%}" for x in matrix.index]
)

for i in range(len(matrix.index)):
    for j in range(len(matrix.columns)):
        ax.text(
            j, i,
            f"{matrix.iloc[i, j]:.2f}x",
            ha="center",
            va="center",
            fontsize=10
        )

ax.set_xlabel("Customer Acquisition Cost, USD")
ax.set_ylabel("Monthly Customer Churn")

ax.set_title(
    "Buffer | LTV/CAC Sensitivity Analysis",
    loc="left",
    fontweight="bold"
)

fig.text(
    0.02, 0.02,
    "Illustrative scenarios | "
    "ARPU: $27.91 | Gross margin: 80%",
    fontsize=9
)

fig.tight_layout(rect=[0, 0.05, 1, 1])

fig.savefig(
    FIG / "01_ltv_cac_sensitivity.png",
    dpi=180,
    bbox_inches="tight"
)

plt.close(fig)

# Target thresholds

max_churn = (
    ARPU * MARGIN
    / (TARGET * base["cac_usd"])
)

max_cac = (
    ARPU * MARGIN
    / (TARGET * base["monthly_churn"])
)

min_margin = (
    TARGET * base["cac_usd"]
    * base["monthly_churn"] / ARPU
)

thresholds = pd.DataFrame([{
    "target_ltv_cac": TARGET,
    "max_monthly_churn": max_churn,
    "max_cac_usd": max_cac,
    "min_gross_margin": min_margin,
    "data_type": "ILLUSTRATIVE_SCENARIO"
}])

thresholds.to_csv(
    OUT / "unit_economics_thresholds.csv",
    index=False
)

assert len(df) == 63
assert not df.duplicated(
    ["monthly_churn", "cac_usd"]
).any()

assert np.isclose(
    matrix.loc[0.0615, 120],
    base["ltv_cac_ratio"]
)

print("SENSITIVITY ANALYSIS: SUCCESS")
print(f"Scenarios evaluated: {len(df)}")
print(f"Maximum target churn: {max_churn:.2%}")
print(f"Maximum target CAC: ${max_cac:.2f}")
print(f"Minimum gross margin: {min_margin:.2%}")

print()
print("CHURN-ADJUSTED PAYBACK:")

print(scenarios[[
    "scenario",
    "simple_payback_months",
    "adjusted_payback_months"
]].round(2).to_string(index=False))

print()
print("DATA TYPE: ILLUSTRATIVE SCENARIOS")
