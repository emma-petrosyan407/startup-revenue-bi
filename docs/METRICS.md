# Metric dictionary — v0.1

## Observed historical input

| Field | Definition / unit |
|---|---|
| month | Reporting calendar month, first day (ISO date). |
| published_date | Date shown on source report. |
| source_url | Individual primary report. |
| mrr_usd | Monthly recurring revenue reported by management, USD/month. |
| arr_usd | Annualized recurring revenue run rate reported by management, USD/year. Not actual annual recognized revenue. |
| customers | Reported paying customer count. |
| mau | Reported monthly active users, not necessarily paying customers. |
| arpu_usd | Reported monthly revenue per user/account metric in USD; test compared with MRR / customers, resolve differences. |
| team_size | Headcount reported in the update. |
| net_income_usd | Reported monthly net income, USD; accrual metric, can be negative. |
| bank_balance_usd | Reported end-of-month bank balance, USD. A stock, not monthly cash flow. |
| mrr_mom_reported_pct | Source-reported percent change. |
| mrr_definition | period_end_cancellation before Aug 2025; immediate_cancellation starting Aug 2025, based on management's disclosure. No historical restatement applied. |

## Derived in later modules

- Reported-series MRR growth = (current headline MRR / previous headline MRR - 1) × 100%; label definition changes. Missing prior month implies missing growth.
- Absolute monthly cash change = current bank balance minus prior bank balance. This is not operating cash flow or operating burn by itself.
- NRR and GRR require a matched opening customer cohort and its movements.
- CAC requires eligible acquisition spending and gross newly acquired customers over a consistently defined attribution window.
- LTV and payback require a documented margin, customer cohort and cost assumptions. A disclosed LTV value and an internally recalculated LTV are distinct measures.

## Scenario inputs (future, hypothetical)

Customer and subscription event histories, plans, invoicing, payments, marketing spend, operating costs and opening cash for an illustrative SaaS business. All scenario metrics must be marked modeled.
