WITH source AS (
    SELECT * FROM {{ source('bronze', 'sales_orders') }}
)

SELECT
    CAST(order_id AS STRING) AS order_id,
    CAST(customer_id AS STRING) AS customer_id,
    CAST(order_date AS DATE) AS order_date,
    UPPER(TRIM(channel)) AS channel,
    TRIM(region) AS region,
    CAST(store_id AS STRING) AS store_id,
    CAST(sales_rep_id AS STRING) AS sales_rep_id,
    TRIM(order_status) AS order_status,
    NULLIF(TRIM(promo_code), '') AS promo_code
FROM source
