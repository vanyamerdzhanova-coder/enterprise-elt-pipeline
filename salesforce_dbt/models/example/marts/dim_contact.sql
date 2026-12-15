
{{ config(materialized='table', schema='marts') }}

SELECT
    c.contact_id,
    c.first_name,
    c.last_name,
    c.full_name,
    c.account_id,
    a.account_name,
    c.email,
    c.phone,
    c.title,
    c.department,
    c.lead_source,
    c.owner_id,
    c.created_at,
    c.last_modified_at,
    c.loaded_at
FROM {{ ref('stg_salesforce_contact') }} AS c
LEFT JOIN {{ ref('dim_account') }} AS a
    ON c.account_id = a.account_id
