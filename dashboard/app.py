
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
MARTS = ROOT / "data" / "marts" / "day05"

st.set_page_config(
    page_title="Startup Revenue & BI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data(filename):
    return pd.read_csv(MARTS / filename)

st.sidebar.title("Startup BI")

st.sidebar.caption(
    "Revenue, Customer Analytics & Decision Intelligence"
)

page = st.sidebar.radio(
    "Navigation",
    ["AI Business Copilot",
        "Executive Overview",
        "Revenue & Growth",
        "Unit Economics",
        "Customer Analytics",
        "Machine Learning",
        "Retention Strategy",
        "Methodology"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Independent analytical portfolio project. "
    "SaaS financial and Telco customer datasets "
    "are analyzed separately."
)

if page == "Executive Overview":

    from pathlib import Path
    import pandas as pd
    import plotly.express as px

    overview_root = (
        Path(__file__).resolve().parents[1]
        / "data" / "marts" / "day05"
    )

    revenue = pd.read_csv(
        overview_root / "revenue_executive_kpis.csv"
    ).set_index("Metric")["Value"]

    backtest = pd.read_csv(
        overview_root / "retention_backtest_mart.csv"
    )

    ml = pd.read_csv(
        overview_root / "ml_metrics_mart.csv"
    )

    ml_values = ml.set_index(
        ml.columns[0]
    )[ml.columns[1]]

    strategies = backtest.set_index("Strategy")

    profit = strategies.loc["Profit-Based"]
    mass = strategies.loc["Mass Campaign"]

    cost_reduction = (
        1 - profit["Campaign cost"]
        / mass["Campaign cost"]
    ) * 100

    profit_improvement = (
        profit["Simulated net profit"]
        - mass["Simulated net profit"]
    )

    st.title("Executive Overview")

    st.caption(
        "Startup Revenue & Business Intelligence | "
        "Financial Performance and Customer Retention"
    )

    st.subheader("01 | SaaS Financial Performance")
    st.caption("Buffer · December 2025")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Monthly Recurring Revenue",
        f'${revenue["MRR ($)"]/1e6:.2f}M',
        f'{revenue["Comparable MRR MoM (%)"]:+.2f}% MoM',
        border=True
    )

    c2.metric(
        "Annualized Recurring Revenue",
        f'${revenue["ARR ($)"]/1e6:.2f}M',
        border=True
    )

    c3.metric(
        "Customers",
        f'{revenue["Customers"]:,.0f}',
        f'{revenue["Comparable customer MoM (%)"]:+.2f}% MoM',
        border=True
    )

    c4.metric(
        "Net Income",
        f'${revenue["Net income ($)"]/1000:,.0f}K',
        border=True
    )

    st.caption(
        "ARR is annualized MRR, not realized annual revenue."
    )

    st.divider()

    st.subheader("02 | Customer Retention Performance")

    st.caption(
        "Telco · Independent test sample · "
        "Simulated campaign economics"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Model ROC-AUC",
        f'{ml_values["ROC-AUC"]:.3f}',
        border=True
    )

    c2.metric(
        "Simulated Net Profit",
        f'${profit["Simulated net profit"]:,.0f}',
        border=True
    )

    c3.metric(
        "Campaign Cost Reduction",
        f"{cost_reduction:.1f}%",
        border=True
    )

    c4.metric(
        "Simulated ROI",
        f'{profit["Simulated ROI (%)"]:.1f}%',
        border=True
    )

    chart_col, insight_col = st.columns([1.7, 1])

    with chart_col:

        chart_data = backtest.copy()

        chart_data["Performance"] = (
            chart_data["Simulated net profit"]
            .apply(
                lambda x: "Positive" if x > 0
                else "Negative" if x < 0
                else "Neutral"
            )
        )

        fig = px.bar(
            chart_data,
            x="Simulated net profit",
            y="Strategy",
            orientation="h",
            color="Performance",
            color_discrete_map={
                "Positive": "#16877C",
                "Negative": "#C85A60",
                "Neutral": "#94A3B8"
            },
            text="Simulated net profit",
            title="Retention Strategy Comparison"
        )

        fig.update_traces(
            texttemplate="$%{x:,.0f}",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            template="plotly_white",
            showlegend=False,
            height=360,
            margin=dict(l=10, r=55, t=55, b=35),
            xaxis_title="Simulated net profit, USD",
            yaxis_title=None,
            yaxis=dict(autorange="reversed"),
            xaxis=dict(
                range=[-5000, 11500],
                zeroline=True,
                zerolinecolor="#94A3B8"
            ),
            font=dict(color="#243447")
        )

        st.plotly_chart(fig, width="stretch")

    with insight_col:

        st.markdown("#### Key Business Insights")

        st.metric(
            "Simulated Profit Improvement",
            f"${profit_improvement:,.0f}",
            border=True
        )

        st.markdown(
            "**Profit-Based Targeting** delivers "
            "the highest simulated absolute profit "
            "among evaluated strategies."
        )

        st.markdown(
            "**High Risk Targeting** achieves "
            "the highest simulated ROI."
        )

        st.caption(
            "Cost reduction and profit improvement "
            "are measured against the mass campaign."
        )

    st.divider()

    st.subheader("03 | Analytical Coverage")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Data Marts", 16, border=True)
    c2.metric("Revenue History", "24 months", border=True)
    c3.metric("Customer Records", "7,043", border=True)
    c4.metric("Day 05 QA Checks", "171/171", border=True)

    st.info(
        "Buffer and Telco are independent datasets. "
        "Retention outcomes are simulated and do not "
        "represent realized profit or causal treatment effects."
    )


elif page == "Revenue & Growth":

    st.title("Revenue & Growth")

    st.caption("Source: SaaS financial dataset")

    revenue = load_data("revenue_growth_mart.csv")

    revenue["month"] = pd.to_datetime(
        revenue["month"]
    )

    revenue = revenue.sort_values("month")

    periods = revenue["month"].dt.strftime(
        "%Y-%m"
    ).tolist()

    start_period, end_period = st.select_slider(
        "Select reporting period",
        options=periods,
        value=(periods[0], periods[-1])
    )

    selected = revenue.loc[
        revenue["month"].dt.strftime("%Y-%m").between(
            start_period, end_period
        )
    ].copy()

    latest = selected.iloc[-1]

    def money(value):
        return "N/A" if pd.isna(value) else f"${value:,.2f}"

    def number(value):
        return "N/A" if pd.isna(value) else f"{value:,.0f}"

    def percent(value):
        return "N/A" if pd.isna(value) else f"{value:.2f}%"

    st.caption(f"Reporting month: {end_period}")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("MRR", money(latest["mrr_usd"]), border=True)
    c2.metric("ARR", money(latest["arr_usd"]), border=True)
    c3.metric("Customers", number(latest["customers"]), border=True)
    c4.metric("ARPU", money(latest["arpu_usd"]), border=True)

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "MRR MoM",
        percent(latest["mrr_mom_comparable_pct"])
    , border=True)

    c6.metric(
        "MRR YoY",
        percent(latest["mrr_yoy_comparable_pct"])
    , border=True)

    c7.metric(
        "Net Income",
        money(latest["net_income_usd"])
    , border=True)

    c8.metric(
        "Bank Balance",
        money(latest["bank_balance_usd"])
    , border=True)

    st.divider()

    st.subheader("Recurring Revenue Dynamics")

    fig = px.line(
        selected,
        x="month",
        y="mrr_usd",
        color="segment",
        markers=True,
        labels={
            "month": "Month",
            "mrr_usd": "MRR ($)",
            "segment": "Reporting segment"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.caption(
        "Revenue segments are displayed separately "
        "to preserve changes in reporting methodology."
    )

    left, right = st.columns(2)

    with left:

        st.subheader("Customer Growth")

        fig = px.line(
            selected,
            x="month",
            y="customers",
            markers=True,
            labels={
                "month": "Month",
                "customers": "Customers"
            }
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        st.subheader("ARPU Dynamics")

        fig = px.line(
            selected,
            x="month",
            y="arpu_usd",
            color="segment",
            markers=True,
            labels={
                "month": "Month",
                "arpu_usd": "ARPU ($)"
            }
        )

        st.plotly_chart(fig, width="stretch")

    st.subheader("Comparable Revenue Growth")

    fig = px.bar(
        selected,
        x="month",
        y="mrr_mom_comparable_pct",
        labels={
            "month": "Month",
            "mrr_mom_comparable_pct": "MRR growth (%)"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Revenue Growth Drivers")

    fig = px.bar(
        selected,
        x="month",
        y=[
            "customer_effect_usd",
            "arpu_effect_usd"
        ],
        barmode="relative",
        labels={
            "month": "Month",
            "value": "Revenue contribution ($)",
            "variable": "Growth driver"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Financial Performance")

    fig = px.bar(
        selected,
        x="month",
        y="net_income_usd",
        labels={
            "month": "Month",
            "net_income_usd": "Net income ($)"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Reporting Methodology")

    st.write(latest["mrr_definition"])

    st.subheader("Underlying Data")

    st.dataframe(
        selected,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download selected data",
        data=selected.to_csv(index=False),
        file_name="revenue_growth_export.csv",
        mime="text/csv"
    )


# BEGIN UNIT ECONOMICS MODULE

elif page == "Unit Economics":

    st.title("Unit Economics & Financial Scenarios")

    st.caption(
        "SaaS profitability, customer acquisition "
        "and financial sustainability"
    )

    unit = pd.read_csv(
        ROOT / "reports" / "day03"
        / "unit_economics_scenarios.csv"
    )

    sensitivity = pd.read_csv(
        ROOT / "reports" / "day03"
        / "unit_economics_sensitivity.csv"
    )

    retention = pd.read_csv(
        ROOT / "reports" / "day03"
        / "retention_actuals.csv"
    )

    st.info(
        "Unit economics scenarios are modeled estimates, "
        "not verified actual acquisition costs."
    )

    selected_scenario = st.selectbox(
        "Select financial scenario",
        unit["scenario"].tolist()
    )

    selected = unit.loc[
        unit["scenario"] == selected_scenario
    ].iloc[0]

    def format_metric(value, prefix="", suffix=""):
        if pd.isna(value):
            return "N/A"
        return f"{prefix}{value:,.2f}{suffix}"

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Modeled LTV",
        format_metric(
            selected["modeled_ltv_usd"], "$"
        )
    , border=True)

    c2.metric(
        "CAC",
        format_metric(
            selected["cac_usd"], "$"
        )
    , border=True)

    c3.metric(
        "LTV / CAC",
        format_metric(
            selected["ltv_cac_ratio"],
            suffix="x"
        )
    , border=True)

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Simple Payback",
        format_metric(
            selected["simple_payback_months"],
            suffix=" months"
        )
    , border=True)

    c5.metric(
        "Gross Margin",
        format_metric(
            selected["gross_margin"] * 100,
            suffix="%"
        )
    , border=True)

    c6.metric(
        "Monthly Churn",
        format_metric(
            selected["monthly_churn"] * 100,
            suffix="%"
        )
    , border=True)

    st.divider()

    st.subheader("Financial Scenario Comparison")

    comparison = unit.set_index("scenario")

    left, right = st.columns(2)

    with left:

        st.markdown("**LTV vs CAC ($)**")

        chart = px.bar(
            unit, x="scenario", y=["modeled_ltv_usd", "cac_usd"],
            barmode="group", labels={"value": "USD", "scenario": "Scenario", "variable": "Metric"},
            category_orders={"scenario": ["Pessimistic", "Base", "Optimistic"]},
            color_discrete_sequence=["#14857C", "#52749A"]
        )
        chart.for_each_trace(lambda t: t.update(name={"modeled_ltv_usd": "Modeled LTV", "cac_usd": "CAC"}.get(t.name, t.name)))
        st.plotly_chart(chart, width="stretch")

    with right:

        st.markdown("**LTV / CAC Ratio**")

        st.bar_chart(
            comparison["ltv_cac_ratio"]
        )

    st.markdown(
        "**Simple Payback Period (months)**"
    )

    st.bar_chart(
        comparison["simple_payback_months"]
    )

    st.dataframe(
        unit,
        hide_index=True
    )

    st.divider()

    st.subheader("LTV / CAC Sensitivity Analysis")

    st.caption(
        "How acquisition costs and customer churn "
        "affect business profitability."
    )

    sensitivity_filtered = sensitivity.copy()

    for field in ["arpu_usd", "gross_margin"]:

        options = sorted(
            sensitivity_filtered[field]
            .dropna().unique().tolist()
        )

        if len(options) > 1:

            value = st.selectbox(
                f"Select {field}",
                options,
                key=f"sensitivity_{field}"
            )

            sensitivity_filtered = (
                sensitivity_filtered.loc[
                    sensitivity_filtered[field] == value
                ]
            )

    matrix = sensitivity_filtered.pivot(
        index="monthly_churn",
        columns="cac_usd",
        values="ltv_cac_ratio"
    )

    matrix.index = [
        f"{value:.1%}" for value in matrix.index
    ]

    matrix.columns = [
        f"${value:,.0f}" for value in matrix.columns
    ]

    matrix.index.name = "Monthly Churn"
    matrix.columns.name = "CAC"

    def highlight_target(value):

        if pd.isna(value):
            return ""

        if value >= 3:
            return (
                "background-color: #DCFCE7;"
                "color: #166534;"
            )

        if value >= 1:
            return (
                "background-color: #FEF3C7;"
                "color: #92400E;"
            )

        return (
            "background-color: #FEE2E2;"
            "color: #991B1B;"
        )

    st.dataframe(
        matrix.style
        .map(highlight_target)
        .format("{:.2f}x", na_rep="N/A")
    )

    st.caption(
        "Green: LTV/CAC >= 3x. "
        "Yellow: 1x to below 3x. "
        "Red: below 1x."
    )

    st.divider()

    st.subheader("Historical Retention Indicators")

    retention = retention.sort_values("month")

    left, right = st.columns(2)

    with left:

        st.markdown(
            "**Reported Customer Churn (%)**"
        )

        st.line_chart(
            retention.set_index("month")[
                "customer_churn_pct"
            ]
        )

    with right:

        st.markdown("**Reported LTV ($)**")

        st.line_chart(
            retention.set_index("month")[
                "ltv_reported_usd"
            ]
        )

    st.dataframe(
        retention,
        hide_index=True
    )

    st.divider()

    st.subheader("Methodology & Limitations")

    st.markdown("""
    - LTV is estimated using monthly gross profit
      and assumed customer churn.
    - CAC is a scenario assumption.
    - Simple payback excludes the effect of future churn.
    - LTV/CAC of 3x is a planning benchmark,
      not a universal profitability rule.
    - Reported historical LTV and modeled LTV
      may use different methodologies.
    - Scenario results should not be interpreted
      as realized financial performance.
    """)

# END UNIT ECONOMICS MODULE

# BEGIN CUSTOMER ANALYTICS MODULE

elif page == "Customer Analytics":

    st.title("Customer Analytics & Churn")
    st.caption("Customer segmentation and revenue risk analysis")

    st.info(
        "Source: Telco Customer Churn dataset. "
        "Independent from the SaaS financial dataset."
    )

    customer_dir = ROOT / "reports" / "day04"

    metrics = pd.read_csv(
        customer_dir / "customer_metrics.csv"
    )

    contract = pd.read_csv(
        customer_dir / "churn_by_contract.csv"
    )

    tenure = pd.read_csv(
        customer_dir / "churn_by_tenure.csv"
    )

    segments = pd.read_csv(
        customer_dir / "churn_by_segment.csv"
    )

    risk = pd.read_csv(
        customer_dir / "revenue_risk_summary.csv"
    )

    st.subheader("Customer Overview")

    cols = st.columns(3)

    for i, (_, row) in enumerate(metrics.iterrows()):
        label = str(row.iloc[0])
        value = row.iloc[1]
        if pd.isna(value):
            display = "N/A"
        elif "(%)" in label:
            display = f"{float(value):.2f}%"
        elif "($)" in label:
            display = f"${float(value):,.2f}"
        elif "months" in label.lower():
            display = f"{float(value):.1f} months"
        else:
            display = f"{float(value):,.0f}"
        cols[i % 3].metric(label, display, border=True)

    st.divider()

    st.subheader("Churn by Contract Type")

    st.bar_chart(
        contract.set_index("Contract")["churn_rate"]
    )

    st.dataframe(
        contract,
        width="stretch",
        hide_index=True
    )

    st.subheader("Churn by Customer Tenure")

    st.bar_chart(
        tenure.set_index("TenureGroup")["churn_rate"]
    )

    st.subheader("Customer Segmentation")

    selected_feature = st.selectbox(
        "Select segmentation feature",
        segments["feature"].dropna().unique()
    )

    filtered = segments[
        segments["feature"] == selected_feature
    ]

    st.bar_chart(
        filtered.set_index("segment")["churn_rate"]
    )

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True
    )

    st.subheader("Customer Risk Matrix")

    matrix = pd.read_csv(
        customer_dir / "churn_risk_matrix.csv"
    )

    st.dataframe(
        matrix,
        width="stretch",
        hide_index=True
    )

    st.subheader("Revenue at Risk")

    st.dataframe(
        risk,
        width="stretch",
        hide_index=True
    )

    st.subheader("Management Implications")

    st.markdown("""
    - Prioritize customer segments with elevated churn.
    - Combine churn risk with customer revenue.
    - Evaluate retention costs before launching campaigns.
    - Validate retention effectiveness experimentally.
    """)

# END CUSTOMER ANALYTICS MODULE

# BEGIN MACHINE LEARNING MODULE

elif page == "Machine Learning":

    st.title("Machine Learning & Churn Prediction")

    st.caption(
        "Predictive analytics and model performance"
    )

    st.info(
        "Model evaluation is based on the Telco dataset."
    )

    ml_dir = ROOT / "reports" / "day04"

    cv = pd.read_csv(
        ml_dir / "ml_cross_validation_results.csv"
    )

    test = pd.read_csv(
        ml_dir / "ml_test_metrics.csv"
    )

    importance = pd.read_csv(
        ml_dir / "ml_feature_importance.csv"
    )

    calibration = pd.read_csv(
        ml_dir / "ml_calibration.csv"
    )

    st.subheader("Test Set Performance")

    cols = st.columns(3)

    for i, (_, row) in enumerate(test.iterrows()):

        value = row.iloc[1]

        if isinstance(value, (int, float)):
            value = f"{value:.4f}"

        cols[i % 3].metric(
            str(row.iloc[0]),
            str(value)
        , border=True)

    st.divider()

    st.info("On the held-out test set, ROC-AUC measures ranking quality, while precision and recall describe the classification trade-off. The model misses some churners at its evaluated threshold; campaign targeting should also consider expected financial value.")

    st.subheader("Cross-Validation Results")

    st.dataframe(
        cv,
        width="stretch",
        hide_index=True
    )

    st.subheader("Model Comparison")

    available_metrics = [
        col for col in cv.columns
        if col != "Model"
        and pd.api.types.is_numeric_dtype(cv[col])
        and not col.endswith("_std")
    ]

    if available_metrics:

        selected_metric = st.selectbox(
            "Evaluation metric",
            available_metrics
        )

        st.bar_chart(
            cv.set_index("Model")[selected_metric]
        )

    st.subheader("Feature Importance")

    top_n = st.slider(
        "Number of features",
        min_value=5,
        max_value=len(importance),
        value=min(10, len(importance))
    )

    top_features = importance.sort_values(
        "importance_mean",
        ascending=False
    ).head(top_n)

    st.bar_chart(
        top_features.set_index(
            "feature"
        )["importance_mean"]
    )

    st.dataframe(
        top_features,
        width="stretch",
        hide_index=True
    )

    st.subheader("Probability Calibration")

    st.line_chart(
        calibration.set_index(
            "mean_predicted_probability"
        )["observed_churn_rate"]
    )

    st.dataframe(
        calibration,
        width="stretch",
        hide_index=True
    )

    st.subheader("Model Diagnostics")

    figure_dir = ROOT / "reports" / "figures" / "day04"

    col1, col2 = st.columns(2)

    with col1:
        st.image(
            str(figure_dir / "06_confusion_matrix.png")
        )

    with col2:
        st.image(
            str(figure_dir / "07_roc_pr_curves.png")
        )

    st.subheader("Model Limitations")

    st.markdown("""
    - Predictive importance does not establish causality.
    - Churn probabilities are estimates, not guarantees.
    - Model performance may change over time.
    - Retention effectiveness requires experimental validation.
    - Financial outcomes depend on campaign assumptions.
    """)

# END MACHINE LEARNING MODULE

# BEGIN RETENTION STRATEGY MODULE

elif page == "Retention Strategy":

    st.title("Retention Strategy & Budget Optimization")

    st.caption(
        "Decision support for customer retention campaigns"
    )

    st.info(
        "Source: Telco Customer Churn dataset. "
        "Financial results are modeled estimates, "
        "not realized campaign profits."
    )

    retention_dir = ROOT / "reports" / "day04"

    def read_retention(filename):
        return pd.read_csv(retention_dir / filename)

    def retention_chart(df, label, key):

        numeric_cols = df.select_dtypes(
            include="number"
        ).columns.tolist()

        if not numeric_cols:
            st.dataframe(df, hide_index=True)
            return

        metric = st.selectbox(
            "Select metric",
            numeric_cols,
            key=key
        )

        chart_data = df.copy()

        if label in chart_data.columns:
            chart_data = chart_data.set_index(label)

        st.bar_chart(chart_data[metric])

    kpis = read_retention(
        "retention_executive_kpis.csv"
    )

    assumptions = read_retention(
        "retention_campaign_assumptions.csv"
    )

    strategies = read_retention(
        "retention_strategy_comparison.csv"
    )

    budget = read_retention(
        "retention_budget_optimization.csv"
    )

    scenarios = read_retention(
        "retention_financial_scenarios.csv"
    )

    sensitivity = read_retention(
        "retention_sensitivity_matrix.csv"
    )

    break_even = read_retention(
        "retention_campaign_break_even.csv"
    )

    test_comparison = read_retention(
        "retention_test_strategy_comparison.csv"
    )

    backtest = read_retention(
        "retention_historical_backtest.csv"
    )

    validation = read_retention(
        "retention_profit_validation.csv"
    )

    st.subheader("Executive Retention KPIs")

    profit_case = backtest.loc[backtest["Strategy"] == "Profit-Based"].iloc[0]
    mass_case = backtest.loc[backtest["Strategy"] == "Mass Campaign"].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Simulated net profit", f"${profit_case['Simulated net profit']:,.0f}", border=True)
    c2.metric("Simulated ROI", f"{profit_case['Simulated ROI (%)']:.1f}%", border=True)
    c3.metric("Campaign cost reduction", f"{1-profit_case['Campaign cost']/mass_case['Campaign cost']:.1%}", border=True)
    st.caption("Profit-Based targeting on the held-out test sample; cost reduction versus Mass Campaign. Outcomes are simulated.")

    st.dataframe(
        kpis,
        hide_index=True,
        width="stretch"
    )

    st.divider()

    st.subheader("Campaign Assumptions")

    assumptions_display = assumptions.copy()
    assumptions_display["Value"] = assumptions_display.apply(
        lambda r: f"{float(r['Value']):.0%}" if r['Parameter'] in ("Gross margin", "Retention effectiveness")
        else f"${float(r['Value']):,.2f}" if r['Parameter'] == "Cost per targeted customer"
        else str(r['Value']), axis=1
    )
    st.dataframe(
        assumptions_display,
        hide_index=True,
        width="stretch"
    )

    st.warning(
        "Campaign effectiveness and costs are assumptions. "
        "They require validation through a controlled experiment."
    )

    st.subheader("Retention Strategy Comparison")

    retention_chart(
        strategies,
        strategies.columns[0],
        "retention_strategy_metric"
    )

    st.dataframe(
        strategies,
        hide_index=True,
        width="stretch"
    )

    st.divider()

    st.subheader("Budget Optimization")

    budget_index = st.select_slider(
        "Select modeled budget scenario",
        options=list(range(len(budget))),
        format_func=lambda i: str(budget.iloc[i, 0])
    )

    selected_budget = budget.iloc[budget_index]

    budget_metrics = st.columns(3)

    for i, (name, value) in enumerate(
        selected_budget.items()
    ):

        if pd.isna(value):
            formatted = "N/A"
        elif isinstance(value, (int, float)):
            formatted = f"{value:,.2f}"
        else:
            formatted = str(value)

        budget_metrics[i % 3].metric(
            str(name),
            formatted
        , border=True)

    st.dataframe(
        budget,
        hide_index=True,
        width="stretch"
    )

    st.image(
        str(
            ROOT / "reports" / "figures" / "day04"
            / "12_retention_budget_optimization.png"
        )
    )

    st.divider()

    st.subheader("Financial Scenarios")

    retention_chart(
        scenarios,
        scenarios.columns[0],
        "retention_scenario_metric"
    )

    st.dataframe(
        scenarios,
        hide_index=True,
        width="stretch"
    )

    st.subheader("Sensitivity Analysis")

    st.dataframe(
        sensitivity,
        hide_index=True,
        width="stretch"
    )

    st.image(
        str(
            ROOT / "reports" / "figures" / "day04"
            / "13_retention_sensitivity_heatmap.png"
        )
    )

    st.subheader("Break-even Analysis")

    st.dataframe(
        break_even,
        hide_index=True,
        width="stretch"
    )

    st.divider()

    st.subheader("Strategy Validation")

    tab1, tab2, tab3 = st.tabs([
        "Test Set",
        "Historical Backtest",
        "Profit Validation"
    ])

    with tab1:

        st.dataframe(
            test_comparison,
            hide_index=True,
            width="stretch"
        )

    with tab2:

        st.dataframe(
            backtest,
            hide_index=True,
            width="stretch"
        )

    with tab3:

        st.dataframe(
            validation,
            hide_index=True,
            width="stretch"
        )

        st.image(
            str(
                ROOT / "reports" / "figures" / "day04"
                / "15_retention_profit_validation.png"
            )
        )

    st.divider()

    st.subheader("Management Recommendations")

    st.markdown("""
    1. Prioritize customers by expected incremental profit.
    2. Allocate budget within financial constraints.
    3. Compare targeted campaigns with baseline strategies.
    4. Monitor campaign costs and break-even effectiveness.
    5. Validate incremental retention using a randomized experiment.
    6. Recalibrate the churn model when new data becomes available.
    """)

    st.subheader("Interpretation and Limitations")

    st.markdown("""
    - Churn prediction does not measure treatment effectiveness.
    - Historical validation does not establish causal impact.
    - Expected profit depends on modeled assumptions.
    - Actual campaign ROI requires experimental evidence.
    """)

# END RETENTION STRATEGY MODULE

# BEGIN METHODOLOGY MODULE

elif page == "AI Business Copilot":
    # Cloud import path
    import sys
    from pathlib import Path as _ImportPath

    sys.path.insert(0, str(_ImportPath(__file__).resolve().parents[1]))

    from dashboard.copilot_page import render_copilot
    render_copilot()

elif page == "Methodology":

    st.title("Methodology & Data Quality")

    st.caption(
        "Data sources, metric definitions, "
        "analytical assumptions and limitations"
    )

    st.subheader("1. Project Architecture")

    st.markdown("""
    The analytical system consists of two independent
    business cases:

    - SaaS revenue growth and unit economics.
    - Telecom customer churn and retention optimization.

    These datasets represent different businesses
    and must not be aggregated into a single
    company-level financial report.
    """)

    st.subheader("2. Data Sources")

    sources = pd.DataFrame([
        {
            "Module": "Revenue & Growth",
            "Source": "Public SaaS financial reports",
            "Data type": "Historical observations"
        },
        {
            "Module": "Unit Economics",
            "Source": "SaaS reports and assumptions",
            "Data type": "Historical and modeled"
        },
        {
            "Module": "Customer Analytics",
            "Source": "Telco Customer Churn",
            "Data type": "Customer-level dataset"
        },
        {
            "Module": "Machine Learning",
            "Source": "Telco Customer Churn",
            "Data type": "Predictive estimates"
        },
        {
            "Module": "Retention Strategy",
            "Source": "ML predictions and assumptions",
            "Data type": "Modeled financial outcomes"
        }
    ])

    st.dataframe(
        sources,
        hide_index=True,
        width="stretch"
    )

    st.subheader("3. Metric Dictionary")

    metric_dictionary = pd.DataFrame([
        ["MRR", "Monthly recurring revenue", "USD"],
        ["ARR", "MRR multiplied by 12", "USD"],
        ["ARPU", "MRR divided by customers", "USD"],
        ["MoM Growth", "Current / previous - 1", "%"],
        ["Churn Rate", "Churned / eligible customers", "%"],
        ["Retention Rate", "1 - churn rate", "%"],
        ["CAC", "Customer acquisition cost", "USD"],
        ["Gross Margin", "Gross profit / revenue", "%"],
        ["LTV", "ARPU x gross margin / monthly churn", "USD"],
        ["LTV/CAC", "Modeled LTV divided by CAC", "Ratio"],
        ["Payback", "CAC / monthly gross profit", "Months"],
        ["ROC AUC", "Ranking discrimination", "0-1"],
        ["PR AUC", "Precision-recall performance", "0-1"],
        ["Precision", "TP / (TP + FP)", "%"],
        ["Recall", "TP / (TP + FN)", "%"],
        ["Expected Profit", "Incremental benefit - cost", "USD"],
        ["ROI", "Incremental profit / campaign cost", "%"]
    ], columns=[
        "Metric",
        "Definition",
        "Unit"
    ])

    st.dataframe(
        metric_dictionary,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "LTV and simple payback formulas use constant "
        "unit economics assumptions. Adjusted payback "
        "may additionally account for customer attrition."
    )

    st.subheader("4. Analytical Methods")

    st.markdown("""
    **Revenue Analytics**

    - Monthly and annual growth analysis.
    - Revenue decomposition.
    - Customer and ARPU contribution analysis.
    - Reporting definition reconciliation.

    **Financial Analytics**

    - SaaS unit economics.
    - Scenario modeling.
    - Sensitivity analysis.
    - Break-even analysis.

    **Customer Analytics and Machine Learning**

    - Customer segmentation.
    - Churn classification.
    - Cross-validation and test-set evaluation.
    - Feature importance.
    - Probability calibration.

    **Decision Support**

    - Expected retention campaign economics.
    - Customer prioritization.
    - Budget-constrained optimization.
    - Strategy comparison and validation.
    """)

    st.subheader("5. Data Quality")

    quality_path = (
        ROOT / "reports" / "day05"
        / "bi_source_quality.csv"
    )

    if quality_path.exists():

        quality = pd.read_csv(quality_path)

        st.dataframe(
            quality,
            hide_index=True,
            width="stretch"
        )

    else:

        st.warning("Data quality report is unavailable.")

    st.markdown("""
    Missing values are not automatically treated as zero.
    Growth metrics may be unavailable for the first
    observation or across reporting definition changes.
    """)

    st.subheader("6. Model Assumptions")

    st.markdown("""
    - Financial scenarios depend on CAC, gross margin
      and churn assumptions.
    - Predicted churn probabilities are uncertain.
    - Retention effectiveness is a scenario assumption.
    - Historical patterns may change over time.
    - Public financial metrics may have changing definitions.
    """)

    st.subheader("7. Limitations")

    st.warning(
        "Predictive performance does not establish "
        "causal campaign effectiveness."
    )

    st.markdown("""
    - No claim of realized retention campaign profit.
    - No causal interpretation of feature importance.
    - No aggregation of unrelated business datasets.
    - No guarantee of future financial performance.
    - Retention uplift requires randomized validation.
    """)

    st.subheader("8. Reproducibility")

    st.code(
        "python -m streamlit run dashboard/app.py",
        language="bash"
    )

    st.markdown("""
    Project components:

    - Python analytical scripts.
    - SQL queries.
    - Jupyter notebooks.
    - CSV analytical reports.
    - Excel financial model.
    - Streamlit BI dashboard.
    - Git version control.
    """)

    st.divider()

    st.caption(
        "Startup Revenue & Business Intelligence | "
        "Independent analytical portfolio project"
    )

# END METHODOLOGY MODULE

else:
    st.title(page)
    st.info("Analytical module under development.")
