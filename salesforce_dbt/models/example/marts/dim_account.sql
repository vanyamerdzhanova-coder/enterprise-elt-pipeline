
{{ config(materialized='table', schema='marts') }}

SELECT
    account_id,
    account_name,
    industry,
    account_type,
    billing_country,
    annual_revenue,
    number_of_employees,
    created_at,
    last_modified_at
FROM {{ ref('stg_salesforce_accounts') }}

