WITH orders AS (
    SELECT * FROM {{ ref('stg_sales_orders') }}
),
margin AS (
    SELECT * FROM {{ ref('int_order_margin') }}
),
customers AS (
    SELECT * FROM {{ ref('stg_customers') }}
),
products AS (
    SELECT
        CAST(product_id AS STRING) AS product_id,
        TRIM(category) AS category,
        TRIM(subcategory) AS subcategory
    FROM {{ source('bronze', 'products') }}
)

SELECT
    o.order_date,
    o.order_id,
    m.order_item_id,
    o.customer_id,
    m.product_id,
    o.channel,
    o.region,
    c.segment,
    p.category,
    p.subcategory,
    m.quantity,
    m.gross_sales,
    m.net_sales,
    m.approved_refund_amount,
    m.net_revenue_after_returns AS net_revenue,
    m.cogs,
    m.gross_margin_after_returns AS gross_margin
FROM margin m
JOIN orders o
    ON m.order_id = o.order_id
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
LEFT JOIN products p
    ON m.product_id = p.product_id
WHERE o.order_status = 'Completed'
