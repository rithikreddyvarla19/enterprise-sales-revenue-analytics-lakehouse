SELECT
    CAST(customer_id AS STRING) AS customer_id,
    TRIM(customer_name) AS customer_name,
    TRIM(segment) AS segment,
    TRIM(home_region) AS home_region,
    CAST(signup_date AS DATE) AS signup_date,
    CAST(is_loyalty_member AS BOOLEAN) AS is_loyalty_member,
    TRIM(account_status) AS account_status
FROM {{ source('bronze', 'customers') }}
