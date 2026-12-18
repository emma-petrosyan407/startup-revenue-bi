# Day 03 — Additional public dashboard data

Source: https://buffer.com/metrics

Observed date: 2026-12-18.
Collection: exact values from visible chart tooltips using the public dashboard's
three-year range, manually transcribed. No API extraction or synthetic data is claimed.

Coverage: August–December 2025 for Customer Churn and LTV; December 2025
for the five MRR movement components; November and December 2025 for dashboard
MRR opening and closing values. Other historical months have not been collected
in this supplement. The displayed MRR levels are rounded to whole USD.

The public dashboard is a distinct source vintage from monthly shareholder
updates. Buffer describes a change in cancellation recognition and retrospective
updates to open historical charts at
https://buffer.com/resources/lower-mrr-arr/ .
Do not overwrite monthly shareholder data or assume the definitions/vintages match.

Reported LTV is retained as displayed by the company; its precise model (including
whether gross margin is incorporated) has not been verified. The implied monthly
retention metric equals 100 minus reported customer churn and is not cohort retention.

December movement sum = $11,053.54. Dashboard MRR level change = $11,376.
Residual = $322.46 (level change minus movement sum). Shareholder MRR level
change = $10,866; its residual relative to dashboard movements is -$187.54.
Neither gap is silently allocated to a movement component. Do not interpret
these mixed-vintage measures as reconciled or label movement-based estimates
as actual cohort NRR/GRR. Actual CAC, gross margin and cohort NRR/GRR remain
unverified. Scenario parameters will be maintained separately.

Reproduce: python scripts/build_retention_actuals.py
