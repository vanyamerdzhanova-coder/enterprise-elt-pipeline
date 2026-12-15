
{{ config(materialized='table', schema='marts') }}

SELECT
    o.opportunity_id,
    o.opportunity_name,
    o.account_id,
    a.account_name,
    o.stage_name,
    o.amount,
    o.close_date,
    o.probability,
    o.is_closed,
    o.is_won,
    o.created_at,
    o.last_modified_at
FROM {{ ref('stg_salesforce_opportunities') }} o
LEFT JOIN {{ ref('dim_account') }} a
    ON o.account_id = a.account_id

