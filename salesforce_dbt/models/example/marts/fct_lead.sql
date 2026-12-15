
{{ config(materialized='table', schema='marts') }}

SELECT
    lead_id,
    first_name,
    last_name,
    full_name,
    company_name,
    title,
    email,
    phone,
    lead_status,
    industry,
    lead_source,
    lead_rating,
    is_converted,
    converted_date,
    converted_account_id,
    converted_contact_id,
    converted_opportunity_id,
    owner_id,

    1 AS lead_count,

    CASE
        WHEN is_converted = TRUE THEN 1
        ELSE 0
    END AS converted_lead_count,

    CASE
        WHEN is_converted = TRUE
        THEN converted_date - (created_at AT TIME ZONE 'UTC')::date
        ELSE NULL
    END AS days_to_convert,

    created_at,
    last_modified_at,
    loaded_at

FROM {{ ref('stg_salesforce_lead') }}
