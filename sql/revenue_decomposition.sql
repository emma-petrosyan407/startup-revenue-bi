WITH monthly AS (
    SELECT
        month,
        mrr_usd,
        customers,
        mrr_definition,
        1.0 * mrr_usd / customers AS arpu
    FROM buffer_monthly
),
previous_month AS (
    SELECT
        *,
        LAG(mrr_usd) OVER (
            ORDER BY month
        ) AS mrr_prev,
        LAG(customers) OVER (
            ORDER BY month
        ) AS customers_prev,
        LAG(arpu) OVER (
            ORDER BY month
        ) AS arpu_prev,
        LAG(mrr_definition) OVER (
            ORDER BY month
        ) AS definition_prev
    FROM monthly
),
effects AS (
    SELECT
        month,
        mrr_usd,
        customers,
        arpu,
        mrr_usd - mrr_prev AS mrr_change_usd,

        CASE
            WHEN mrr_definition = definition_prev
            THEN (customers - customers_prev)
                 * (arpu + arpu_prev) / 2.0
        END AS customer_effect_usd,

        CASE
            WHEN mrr_definition = definition_prev
            THEN (arpu - arpu_prev)
                 * (customers + customers_prev) / 2.0
        END AS arpu_effect_usd

    FROM previous_month
)
SELECT
    *,
    customer_effect_usd + arpu_effect_usd
        AS total_effect_usd,

    mrr_change_usd
        - customer_effect_usd
        - arpu_effect_usd
        AS reconciliation_error_usd

FROM effects
ORDER BY month;
