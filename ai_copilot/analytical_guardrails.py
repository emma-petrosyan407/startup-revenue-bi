ANALYTICAL_RULES = """
MANDATORY ANALYTICAL RULES

1. REVENUE
- MRR is normalized monthly recurring revenue.
- MRR is not necessarily recognized accounting revenue.
- ARR is annualized MRR, not a revenue forecast.
- Positive net income does not imply positive cash flow.
- The project contains 24 months of revenue history.
- If only one snapshot is supplied, say that the
  current analytical context contains one snapshot.
- Never claim the entire project lacks historical data.
- Respect changes in metric definitions.

2. UNIT ECONOMICS
- CAC, gross margin and churn are scenario assumptions.
- Modeled LTV is not observed customer lifetime value.
- LTV/CAC of 3x is a heuristic, not a universal rule.
- Simple payback equals CAC divided by monthly
  gross profit per customer.
- Churn does not directly enter this payback formula.
- Never use modeled margin to prove actual profitability.

3. RETENTION
- Buffer and Telco are independent datasets.
- The full Telco dataset contains 7043 customers.
- The independent test sample contains 1409 customers.
- Profit-Based targets 475 test customers.
- Churn coverage is not the percentage of customers saved.
- Historical simulations are not realized campaign results.
- Churn prediction is not causal uplift estimation.
- Campaign effectiveness is an assumed parameter.
- Distinguish expected profit from simulated backtest profit.
- Do not claim a strategy is optimal without comparison.

4. RECOMMENDATIONS
- Distinguish facts, assumptions and hypotheses.
- Do not invent business outcomes.
- Do not prescribe experiment sample sizes without
  statistical power calculations.
- Do not recommend collecting data already present
  in the project.
- State uncertainty and missing analytical context.
"""


# FINANCIAL FORMULA RULES
ANALYTICAL_RULES += """
5. FINANCIAL FORMULAS

ARR = MRR * 12.
ARPU = MRR / paying customers.
Monthly gross profit = ARPU * gross margin.
Modeled LTV = monthly gross profit / monthly churn.
LTV/CAC = LTV / CAC.
Simple payback = CAC / monthly gross profit.

Campaign net profit =
incremental gross profit - campaign cost.

Campaign ROI (%) =
campaign net profit / campaign cost * 100.

If net profit is already supplied,
do not subtract campaign cost again.

If campaign cost is zero, ROI is undefined.

Always distinguish revenue, gross profit,
net profit and cash flow.

Use validated Python calculations when available.
"""


# FINANCIAL_INTERPRETATION_RULES

ANALYTICAL_RULES += """

ADDITIONAL FINANCIAL RULES:

- Never calculate new numerical metrics independently.
- Use only numerical values supplied by analytical tools.
- LTV in this project represents modeled lifetime gross profit.
- LTV/CAC is not revenue divided by acquisition cost.
- Simple payback equals CAC / (ARPU * gross margin).
- Simple payback does not directly depend on churn.
- 5.37 months is less than six months.
- Do not calculate annual retention unless supplied.
- Net income divided by MRR is not accounting net margin.
- Never describe ARPU as high or low without benchmarks.
- A 3x LTV/CAC ratio is a heuristic, not a universal rule.
- Distinguish modeled assumptions from observed metrics.
- Churn coverage is not prevented churn.
- Simulated profit is not realized profit.
- Distinguish a tool's snapshot from the full dataset.
- Answer the specific question concisely.
"""
