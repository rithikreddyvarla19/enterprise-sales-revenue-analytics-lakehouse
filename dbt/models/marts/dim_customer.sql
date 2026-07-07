SELECT
    customer_id,
    customer_name,
    segment,
    home_region,
    signup_date,
    is_loyalty_member,
    account_status,
    CASE
        WHEN account_status = 'Closed' THEN false
        ELSE true
    END AS is_marketable
FROM {{ ref('stg_customers') }}
