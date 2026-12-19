> **Public portfolio edition:** Source code and documentation. Data tables and Excel workbooks are excluded pending redistribution review. Full dashboard execution requires the original analytical data marts.

# Startup Revenue & Business Intelligence

### End-to-End Business Analytics Portfolio Project

Python | SQL | Pandas | NumPy | Scikit-learn |
Excel | Streamlit | Plotly | Git

## Project Overview

An end-to-end analytical project focused on subscription
business performance, revenue growth, unit economics,
customer churn prediction and retention strategy.

The project connects financial analytics, machine learning
and business intelligence to support data-driven decisions.

Two independent datasets are used:

- Buffer: aggregate SaaS financial and operational metrics.
- Telco: customer-level churn and retention analytics.

The datasets are not joined or interpreted as one company.

## Project at a Glance

| Indicator | Result |
|---|---:|
| SaaS revenue history | 24 months |
| Customer records | 7,043 |
| Independent ML test sample | 1,409 |
| Analytical data marts | 16 |
| Interactive BI modules | 7 |
| Financial model worksheets | 7 |
| Automated validation checks | 171/171 |
| Calculation comparisons | 82,564 |
| Clean environment page tests | 7/7 |

## Executive Summary

### Revenue and Growth Analytics

Buffer metrics as of December 2025:

| Metric | Value |
|---|---:|
| Monthly Recurring Revenue | $1,947,103 |
| Annualized Recurring Revenue | $23,365,236 |
| Customers | 69,760 |
| Monthly Active Users | 198,537 |
| ARPU | $27.91 |
| Net Income | $341,037 |
| Bank Balance | $3,141,163 |
| Comparable MRR MoM Growth | 0.56% |
| Comparable Customer MoM Growth | 0.97% |

Revenue analysis accounts for changes in reporting
definitions. Comparable MRR YoY growth is unavailable.

ARR represents annualized MRR, not realized annual revenue.

### Unit Economics

Scenario-based financial modeling evaluates the impact
of churn, gross margin and customer acquisition costs.

| Metric | Pessimistic | Base | Optimistic |
|---|---:|---:|---:|
| Monthly Churn | 8.00% | 6.15% | 4.00% |
| Gross Margin | 70% | 80% | 85% |
| CAC | $180 | $120 | $90 |
| LTV | $244.21 | $363.06 | $593.09 |
| LTV/CAC | 1.36x | 3.03x | 6.59x |
| Payback Months | 9.21 | 5.37 | 3.79 |

The base scenario achieves an LTV/CAC ratio of 3.03x
and a simple payback period of 5.37 months.

These are illustrative scenarios rather than actual
Buffer acquisition costs or gross margins.

### Machine Learning

Four classification approaches were benchmarked:

| Model | Mean ROC-AUC | Mean F1 |
|---|---:|---:|
| Gradient Boosting | 0.8495 | 0.5884 |
| Logistic Regression | 0.8481 | 0.5991 |
| Random Forest | 0.8460 | 0.5826 |
| Dummy Classifier | 0.5000 | 0.0000 |

Final model performance on the independent test sample:

- ROC-AUC: 0.8450
- Average Precision: 0.6619
- Recall: 0.5134
- F1-score: 0.5818
- Brier Score: 0.1356

Model probabilities are used to evaluate the economics
of customer retention decisions.

### Retention Strategy and Business Impact

Five retention strategies were evaluated using a
historical test-sample simulation.

| Strategy | Targets | Cost | Simulated Profit | ROI |
|---|---:|---:|---:|---:|
| Profit-Based | 475 | $9,500 | $9,213 | 97.0% |
| Risk-Based | 286 | $5,720 | $7,700 | 134.6% |
| High Risk | 113 | $2,260 | $4,201 | 185.9% |
| No Campaign | 0 | $0 | $0 | N/A |
| Mass Campaign | 1,409 | $28,180 | -$3,687 | -13.1% |

Compared with the mass campaign, profit-based targeting:

- Reduces campaign spending by 66.3%.
- Improves simulated net profit by approximately $12,900.
- Covers 67.4% of actual churners in the test sample.

Profit-based targeting maximizes simulated absolute profit
among the evaluated strategies, while high-risk targeting
achieves the highest simulated ROI.

These results depend on campaign assumptions and do not
represent realized commercial outcomes.

## Business Intelligence Dashboard

The Streamlit application contains seven modules:

1. Executive Overview
2. Revenue & Growth
3. Unit Economics
4. Customer Analytics
5. Machine Learning
6. Retention Strategy
7. Methodology

The application integrates 16 analytical data marts,
interactive filters, financial scenarios, model diagnostics,
budget optimization and sensitivity analysis.

<!-- DASHBOARD GALLERY START -->
## Interactive BI Dashboard

Seven analytical modules covering financial performance, customer analytics, machine learning and retention economics.

### Executive Overview

![Executive Overview](docs/screenshots/01_executive_overview.png)

<details>
<summary><b>Revenue & Growth</b></summary>

![Revenue & Growth](docs/screenshots/02_revenue_growth.png)

</details>

<details>
<summary><b>Unit Economics</b></summary>

![Unit Economics](docs/screenshots/03_unit_economics.png)

</details>

<details>
<summary><b>Customer Analytics</b></summary>

![Customer Analytics](docs/screenshots/04_customer_analytics.png)

</details>

<details>
<summary><b>Machine Learning</b></summary>

![Machine Learning](docs/screenshots/05_machine_learning.png)

</details>

<details>
<summary><b>Retention Strategy</b></summary>

![Retention Strategy](docs/screenshots/06_retention_strategy.png)

</details>

<details>
<summary><b>Methodology</b></summary>

![Methodology](docs/screenshots/07_methodology.png)

</details>

<!-- DASHBOARD GALLERY END -->

## Financial Modeling

The seven-sheet Excel financial model supports:

- Customer lifetime value estimation.
- Customer acquisition economics.
- Payback period analysis.
- Scenario modeling.
- Sensitivity analysis.

## Project Architecture

    Data Sources
        |
    Data Preparation and Validation
        |
    SQL and Python Analytics
        |
    Financial Modeling and Machine Learning
        |
    Retention Economics
        |
    Analytical Data Marts
        |
    Streamlit Business Intelligence Dashboard

## Repository Structure

    dashboard/     Streamlit application
    data/marts/    Analytical data marts
    notebooks/     Research and development
    reports/       Analytical outputs and validation
    scripts/       Supporting analytical scripts
    docs/          Sources and development documentation

## Running the Dashboard

**Note:** The public repository excludes data marts. The execution instructions below apply to the complete local edition of the project.

From the repository root:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-dashboard.txt
    python -m streamlit run dashboard/app.py

Open http://localhost:8501 in your browser.

The dashboard was successfully tested in a fresh virtual
environment using an independent local Git clone on macOS.

Full pipeline reproduction may require separately obtained
source datasets.

## Quality Assurance

The validation results below refer to the complete local edition of the project.

| Validation Area | Passed |
|---|---:|
| Dashboard Runtime | 7/7 |
| Interactive Controls | 8/8 |
| Business Metrics | 5/5 |
| Retention Economics | 151/151 |
| Total | 171/171 |

An additional clean environment test passed all seven
dashboard pages. Dependency compatibility was verified
using pip check.

## Data Sources and Limitations

See [Source Notes](docs/SOURCE_NOTES.md) for source
documentation.

- Buffer and Telco are independent datasets.
- Revenue reporting definitions may change over time.
- Unit economics scenarios use illustrative assumptions.
- Churn prediction does not establish causal uplift.
- Retention effectiveness is a modeling assumption.
- Simulated profit is not realized commercial profit.
- ROI is undefined when campaign spending is zero.
- Automated checks do not establish the validity of every
  business assumption.
- Data redistribution rights require separate verification.

## Business Recommendations

- Monitor comparable revenue and customer growth metrics.
- Evaluate acquisition economics under alternative
  churn and margin scenarios.
- Prioritize retention customers by expected economic
  value rather than churn probability alone.
- Select campaign strategies according to budget
  constraints and business objectives.
- Validate retention effectiveness through randomized
  experiments before commercial implementation.

## Development Documentation

See [Development Log](docs/DEVELOPMENT_LOG.md) for the
original project documentation and development details.

## Author

Emma Petrosyan

Independent Business Analytics Portfolio Project


## AI Business Copilot

The project includes an AI-assisted business analytics
module integrated into an eight-page Streamlit dashboard.

- Verified financial and operational metrics.
- Analytical guardrails and deterministic calculations.
- Retention strategy evaluation.
- Automated management reports.
- LLM-assisted ranking of approved recommendations.

## Reproducibility and Quality Assurance

- 16 analytical data marts successfully regenerated.
- 16/16 marts matched the original results within
  numerical tolerance.
- 22 automated Copilot tests passed locally.
- 8/8 dashboard pages passed local integration tests.

The reproducibility test covers Day 04 and Day 05,
using previously generated Day 01–03 inputs.

Retention campaign results are simulated estimates,
not observed causal effects or realized profits.
Buffer and IBM Telco represent separate analytical cases.
