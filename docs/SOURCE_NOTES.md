# Source register and limitations

Collected on 2026-12-18 (historical snapshot). One source URL per observation in the CSV. Official archive: https://buffer.com/shareholders

## Collection protocol

- One row represents a calendar month; month is encoded as its first day.
- Publication date records the date stated in the monthly report, not the month being measured.
- Extract levels and MRR month-over-month percentages from the Key numbers section. Strip currency symbols and thousands separators; preserve signs, decimals and reported percentages. Amounts in USD.
- Do not silently reconcile differences, restate historical values, infer missing fields, or use figures published after a forecast origin as historical features.
- The reported metrics are management disclosures, not independently audited ledgers.
- The raw CSV is the frozen starting extract. Revisions should enter a separate versioned table with source, date and reason.

## Known issues from inspection

| Month | Issue | Source / handling |
|---|---|---|
| 2024-04 | Net income is $55,222 in the headline KPI section and $50,222 in the narrative. | [April 2024 report](https://buffer.com/shareholders/april-2024). Keep $55,222 in the raw table, mark unresolved. |
| 2024-05 | Published MRR growth +0.86% differs from growth of approximately +0.61% calculated against April headline MRR. | [May 2024 report](https://buffer.com/shareholders/may-2024). Preserve both values; investigate revisions. |
| 2024 full year | Sum of 12 headline net-income observations is $211,582.04, whereas a later disclosure gives $202,459. | [January 2025 report](https://buffer.com/shareholders/january-2025). Difference $9,123.04; do not assume why or overwrite monthly values. |
| 2025-01 | The company states that it stopped tracking runway after moving out of cash burn. | [January 2025 report](https://buffer.com/shareholders/january-2025). Do not compute a finite runway for positive operating cash flow. |
| 2025-04 | The company attributes the cash balance drop in part to repurchase of shares. | [April 2025 report](https://buffer.com/shareholders/april-2025). Cash changes are not necessarily operating burn. |
| 2025-08 | Buffer switched from recognizing cancellations at the end of the paid subscription period to recognizing cancellation immediately. Headline July/August MRR are not comparable on a consistent basis. | [August 2025 report](https://buffer.com/shareholders/august-2025). Mark a methodology break. No causal inference or model trained across the break without a justified comparable series. |
| 2025-11 | Management attributes lower bank balance primarily to debt payoff and renewal-cycle timing. | [November 2025 report](https://buffer.com/shareholders/november-2025). Distinguish operating, financing and one-time cash movements. |

## Other candidate sources reviewed

- https://buffer.com/metrics — company aggregate dashboard, includes recurring revenue, movements, customer churn and LTV displays. Historical export and metric comparability must still be verified.
- https://www.kaggle.com/competitions/kkbox-churn-prediction-challenge/data — longitudinal subscription data in consumer music streaming. Different business and data-use terms; not joined to Buffer.
- https://datacatalog.chargebee.com/subscription_mrr_history — example of an industry subscription history schema, not a public customer-level dataset.

No private customer-level Buffer billing or acquisition cost datasets have been verified. Do not claim to measure historical CAC/NRR from the monthly totals. No raw-data redistribution rights beyond reporting the public numeric facts have been assessed; preserve attribution and don't distribute copies of the report content.

## Telco Customer Churn

Source: https://github.com/IBM/telco-customer-churn-on-icp4d

Repository license: Apache-2.0.
Dataset identity verified using SHA-256.
The original customer-level dataset is not redistributed.
