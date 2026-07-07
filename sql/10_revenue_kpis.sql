-- Analyst-facing KPI checks used during Power BI validation.

-- Monthly revenue and margin trend.
SELECT
    date_trunc('month', order_date) AS order_month,
    region,
    SUM(gross_sales) AS gross_sales,
    SUM(net_revenue) AS net_revenue,
    SUM(gross_margin) AS gross_margin,
    SUM(gross_margin) / NULLIF(SUM(net_revenue), 0) AS gross_margin_pct,
    SUM(refund_amount) / NULLIF(SUM(net_sales), 0) AS return_rate_amount
FROM gold_sales.fct_sales_daily
GROUP BY 1, 2
ORDER BY 1, 2;

-- Product categories creating the most refund exposure.
SELECT
    category,
    SUM(refund_amount) AS refund_amount,
    SUM(net_sales) AS sales_before_returns,
    SUM(refund_amount) / NULLIF(SUM(net_sales), 0) AS refund_rate
FROM gold_sales.fct_sales_daily
GROUP BY category
HAVING SUM(net_sales) > 0
ORDER BY refund_rate DESC;

-- VLOOKUP-style reconciliation query:
-- match source order-item totals to approved-return totals before BI publishing.
WITH item_totals AS (
    SELECT
        order_item_id,
        order_id,
        SUM(net_sales) AS item_net_sales
    FROM silver_sales.sales_line
    GROUP BY 1, 2
),
return_totals AS (
    SELECT
        order_item_id,
        SUM(approved_refund_amount) AS approved_refund_amount
    FROM silver_sales.sales_line
    GROUP BY 1
)
SELECT
    i.order_id,
    i.order_item_id,
    i.item_net_sales,
    COALESCE(r.approved_refund_amount, 0) AS approved_refund_amount,
    i.item_net_sales - COALESCE(r.approved_refund_amount, 0) AS expected_net_revenue
FROM item_totals i
LEFT JOIN return_totals r
    ON i.order_item_id = r.order_item_id
WHERE COALESCE(r.approved_refund_amount, 0) > i.item_net_sales;
