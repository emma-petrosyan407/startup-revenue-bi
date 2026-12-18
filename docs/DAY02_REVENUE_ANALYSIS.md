# Revenue Growth Analysis

## Business objective

Identify the drivers of recurring revenue growth,
evaluate growth sustainability, and identify
monetization risks for Buffer.

## Methodology

- Monthly recurring revenue decomposition
- Symmetric customer and ARPU factor effects
- Compound monthly growth rate (CMGR)
- Rolling three-month growth analysis
- Python and SQL cross-validation
- Revenue bridge reconciliation
- Methodology-aware period comparisons

## Key findings

- Customer base expansion was the primary
  driver of MRR growth.
- CMGR increased from 0.99% in 2024 to 1.88%
  in the selected pre-change 2025 period.
- Post-change CMGR was 1.23%.
- Declining ARPU offset 16.34% of the positive
  customer effect between August and December 2025.
- Comparable monthly MRR changes totaled $516,269.
- The reported change across the methodology
  boundary was -$73,494.
- Total reported MRR change was $442,775.

## Business recommendations

1. Investigate ARPU by subscription plan and cohort.
2. Analyze acquisition and retention separately.
3. Evaluate upselling and expansion opportunities.
4. Maintain consistent metric definitions.
5. Monitor rolling growth and monetization trends.

## Limitations

- Factor decomposition does not establish causality.
- Net customer growth is not gross acquisition.
- The August 2025 methodology boundary is excluded
  from comparable growth calculations.
- Pre-change and post-change growth rates require
  cautious interpretation.
- Seasonal patterns cannot be established reliably
  from 24 monthly observations.
- Primary-source verification remains necessary
  before public portfolio publication.

## Reproduction

Run the scripts in this order:

1. scripts/audit_sources.py
2. scripts/build_analytics.py
3. scripts/revenue_decomposition.py
4. scripts/run_revenue_sql.py
5. scripts/revenue_growth_analysis.py
6. scripts/plot_revenue_growth.py
7. scripts/revenue_bridge.py

Run all tests:

python -m unittest discover -s tests -v
