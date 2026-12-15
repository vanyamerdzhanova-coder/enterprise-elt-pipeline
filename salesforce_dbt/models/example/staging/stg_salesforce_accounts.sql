
{{ config(materialized='view', schema='staging') }}

SELECT
    id AS account_id,
    name AS account_name,
    industry AS industry,
    type AS account_type,
    billingcountry AS billing_country,
    annualrevenue AS annual_revenue,
    numberofemployees AS number_of_employees,
    ownerid AS owner_id,
    createddate AS created_at,
    lastmodifieddate AS last_modified_at,
    loaded_at AS loaded_at
FROM {{ source('salesforce', 'account') }}
WHERE id IS NOT NULL

