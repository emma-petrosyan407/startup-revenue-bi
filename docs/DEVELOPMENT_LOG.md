# Startup Revenue & Business Intelligence

Independent analyst portfolio project. Day 01 — source discovery and preliminary financial data audit.

## Business question

How sustainable is recurring revenue growth, and how should a SaaS management team evaluate retention, profitability and liquidity before expanding spending?

## Data and scope

The historical case uses public, self-reported monthly shareholder updates from [Buffer](https://buffer.com/shareholders), January 2024 through December 2025. Buffer is an established subscription software company serving creators, agencies and small businesses. This independent research is not commissioned by Buffer.

`data/raw/buffer_monthly_reported.csv` contains 24 monthly observations, values as shown in the reports' Key numbers sections and an individual source URL and publication date for every row. Published data may contain rounding, revisions or inconsistencies. See [source notes](docs/SOURCE_NOTES.md).

Customer-level subscriptions, invoices, cost allocations, and acquisition attribution have not been obtained. They will not be fabricated as historical Buffer facts. If granular records remain unavailable, a separate hypothetical SaaS scenario model will demonstrate subscription mechanics and unit economics with explicit assumptions. Its inputs and outputs will remain distinct from the historical case.

## Run Day 01

Requires Python 3.10+; standard library only.

```bash
python3 scripts/audit_sources.py
python3 -m unittest discover -s tests -v
```

The audit creates `reports/day01/audit_summary.json` and `reports/day01/audit_flags.csv`. Review the flags before using the figures in later calculations.

## Planned deliverables

- Historical revenue, profitability and liquidity analysis with documented metric definitions and source revisions
- Subscription economics scenario model with MRR bridge, retention definitions, CAC/LTV and payback
- Financial planning and cash sensitivity scenarios, with time-based forecast validation if history permits
- Executive BI dashboard and decision memo

See [Day 01 walkthrough](docs/DAY01_RU.md) and [metric dictionary](docs/METRICS.md).

<!-- DAY05_START -->

## Day 05 — Business Intelligence & Quality Assurance

### Interactive BI Dashboard

The project includes a Streamlit-based analytical
application with seven interactive sections:

1. Executive Overview
2. Revenue & Growth
3. Unit Economics
4. Customer Analytics
5. Machine Learning
6. Retention Strategy
7. Methodology

The dashboard integrates 16 analytical data marts
and supports eight analytical filters and controls.

### Analytical Scope

- 24 months of SaaS revenue and growth analytics
- 7,043 Telco customer records
- Revenue, MRR, ARR and ARPU analysis
- LTV, CAC and payback period modeling
- Customer segmentation and churn prediction
- Profit-based retention targeting
- Budget optimization and sensitivity analysis
- Excel financial model with seven worksheets

### Automated Quality Assurance

| Validation area | Checks | Passed |
|---|---:|---:|
| Dashboard runtime | 7 | 7 |
| Dashboard interactions | 8 | 8 |
| Business metrics | 5 | 5 |
| Retention economics | 151 | 151 |
| **Total** | **171** | **171** |

A total of 82,564 individual calculation checks
were completed without detected discrepancies.

The application passed regression testing
after Streamlit code modernization.

### Running the Dashboard

From the project root, execute:

    python -m pip install -r requirements-dashboard.txt
    python -m streamlit run dashboard/app.py

Open http://localhost:8501 in your browser.

### Methodological Limitations

- SaaS and Telco are independent datasets and
  must not be interpreted as a single company.
- Retention effectiveness is a modeling assumption,
  not an experimentally established treatment effect.
- Expected incremental profit represents a
  modeled outcome rather than realized profit.
- Churn prediction does not establish causal uplift.
- LTV estimates depend on simplified assumptions
  about churn, margins and customer lifetime.
- ROI is undefined when campaign spending is zero.
- Automated validation confirms the tested
  calculations and application behavior, not
  the validity of every business assumption.

### Business Applications

The analytical system supports:

- Monitoring revenue and customer growth.
- Evaluating customer acquisition economics.
- Identifying high-risk customer segments.
- Prioritizing economically attractive retention targets.
- Evaluating alternative campaign budgets.
- Assessing financial sensitivity to campaign assumptions.

<!-- DAY05_END -->
