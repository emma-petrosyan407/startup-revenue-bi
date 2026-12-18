from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/figures/day02"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "reports/day02/monthly_growth_analysis.csv",
    parse_dates=["month"]
)

summary = pd.read_csv(
    ROOT / "reports/day02/growth_period_summary.csv"
)

df = df.sort_values("month")

BLUE = "#234E70"
GREEN = "#27896D"
RED = "#C45454"
GRAY = "#64748B"

plt.rcParams.update({
    "figure.figsize": (12, 6),
    "figure.dpi": 120,
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.grid": True,
    "grid.alpha": 0.18,
    "axes.axisbelow": True
})

def save(fig, filename):
    fig.text(
        0.01, 0.01,
        "Source: Buffer shareholder reports | Jan 2024 - Dec 2025",
        fontsize=8,
        color=GRAY
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(
        OUT / filename,
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )
    plt.close(fig)

def format_dates(ax):
    ax.xaxis.set_major_locator(
        mdates.MonthLocator(interval=3)
    )
    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%b %Y")
    )

def mark_break(ax):
    ax.axvline(
        pd.Timestamp("2025-08-01"),
        color=GRAY,
        linestyle="--",
        alpha=0.8,
        label="Methodology change"
    )

def plot_segments(ax, column, color):
    for _, part in df.groupby("segment"):
        ax.plot(
            part["month"],
            part[column],
            color=color,
            linewidth=2.5,
            marker="o",
            markersize=4
        )

# 01. MRR dynamics
fig, ax = plt.subplots()

plot_segments(ax, "mrr_usd", BLUE)
mark_break(ax)

ax.set_title("Buffer | Monthly Recurring Revenue", loc="left")
ax.set_ylabel("MRR, USD")
ax.yaxis.set_major_formatter(
    mtick.FuncFormatter(lambda x, _: f"${x/1e6:.2f}M")
)
format_dates(ax)
ax.legend(frameon=False)

save(fig, "01_mrr_dynamics.png")

# 02. Customer base
fig, ax = plt.subplots()

plot_segments(ax, "customers", BLUE)
mark_break(ax)

ax.set_title("Buffer | Paying Customer Base", loc="left")
ax.set_ylabel("Paying customers")
ax.yaxis.set_major_formatter(
    mtick.StrMethodFormatter("{x:,.0f}")
)
format_dates(ax)
ax.legend(frameon=False)

save(fig, "02_customer_base.png")

# 03. ARPU
fig, ax = plt.subplots()

plot_segments(ax, "arpu_calculated_usd", GREEN)
mark_break(ax)

ax.set_title("Buffer | Average Revenue per Customer", loc="left")
ax.set_ylabel("ARPU, USD")
ax.yaxis.set_major_formatter(
    mtick.StrMethodFormatter("${x:,.2f}")
)
format_dates(ax)
ax.legend(frameon=False)

save(fig, "03_arpu_dynamics.png")

# 04. Growth drivers
fig, ax = plt.subplots()

ax.bar(
    df["month"] - pd.Timedelta(days=5),
    df["customer_effect_usd"],
    width=10,
    color=BLUE,
    label="Customer base effect"
)

ax.bar(
    df["month"] + pd.Timedelta(days=5),
    df["arpu_effect_usd"],
    width=10,
    color=GREEN,
    label="ARPU effect"
)

ax.axhline(0, color=GRAY, linewidth=1)
mark_break(ax)

ax.set_title("Buffer | Monthly MRR Growth Drivers", loc="left")
ax.set_ylabel("Contribution to MRR change, USD")
ax.yaxis.set_major_formatter(
    mtick.FuncFormatter(lambda x, _: f"${x/1000:,.0f}k")
)
format_dates(ax)
ax.legend(frameon=False)

save(fig, "04_mrr_growth_drivers.png")

# 05. Rolling growth
fig, ax = plt.subplots()

plot_segments(ax, "mrr_3m_pct", BLUE)
mark_break(ax)

ax.set_title("Buffer | Rolling Three-Month MRR Growth", loc="left")
ax.set_ylabel("Three-month growth")
ax.yaxis.set_major_formatter(
    mtick.PercentFormatter(xmax=100)
)
format_dates(ax)
ax.legend(frameon=False)

save(fig, "05_rolling_growth.png")

# 06. Period performance
fig, ax = plt.subplots()

bars = ax.bar(
    summary["period"],
    summary["cmgr_pct"],
    color=[BLUE, GREEN, BLUE],
    width=0.55
)

ax.bar_label(
    bars,
    labels=[
        f"{v:.2f}%"
        for v in summary["cmgr_pct"]
    ],
    padding=5
)

ax.set_title("Buffer | Compound Monthly Growth Rate", loc="left")
ax.set_ylabel("CMGR")
ax.yaxis.set_major_formatter(
    mtick.PercentFormatter(xmax=100)
)
ax.set_ylim(0, summary["cmgr_pct"].max() * 1.25)

save(fig, "06_period_performance.png")

print("REVENUE VISUALIZATIONS: SUCCESS")

for path in sorted(OUT.glob("*.png")):
    print(path.name)
