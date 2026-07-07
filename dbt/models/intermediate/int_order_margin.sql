WITH items AS (
    SELECT
        CAST(order_item_id AS STRING) AS order_item_id,
        CAST(order_id AS STRING) AS order_id,
        CAST(product_id AS STRING) AS product_id,
        CAST(quantity AS INT) AS quantity,
        CAST(gross_sales AS DOUBLE) AS gross_sales,
        CAST(net_sales AS DOUBLE) AS net_sales,
        CAST(cogs AS DOUBLE) AS cogs
    FROM {{ source('bronze', 'sales_order_items') }}
),
approved_returns AS (
    SELECT
        CAST(order_item_id AS STRING) AS order_item_id,
        SUM(CASE WHEN approval_status = 'Approved' THEN CAST(refund_amount AS DOUBLE) ELSE 0 END) AS approved_refund_amount,
        SUM(CASE WHEN approval_status = 'Approved' THEN CAST(return_quantity AS INT) ELSE 0 END) AS returned_quantity
    FROM {{ source('bronze', 'returns') }}
    GROUP BY 1
)

SELECT
    i.order_item_id,
    i.order_id,
    i.product_id,
    i.quantity,
    i.gross_sales,
    i.net_sales,
    i.cogs,
    COALESCE(r.approved_refund_amount, 0) AS approved_refund_amount,
    COALESCE(r.returned_quantity, 0) AS returned_quantity,
    i.net_sales - COALESCE(r.approved_refund_amount, 0) AS net_revenue_after_returns,
    i.net_sales - COALESCE(r.approved_refund_amount, 0) - i.cogs AS gross_margin_after_returns
FROM items i
LEFT JOIN approved_returns r
    ON i.order_item_id = r.order_item_id
