
{{ config(materialized='view', schema='staging') }}

SELECT
    id AS lead_id,
    first_name,
    last_name,
    CONCAT_WS(' ', first_name, last_name) AS full_name,
    company AS company_name,
    title,
    email,
    phone,
    status AS lead_status,
    industry,
    lead_source,
    rating AS lead_rating,
    is_converted,
    converted_date,
    converted_account_id,
    converted_contact_id,
    converted_opportunity_id,
    owner_id,
    created_date AS created_at,
    last_modified_date AS last_modified_at,
    loaded_at
FROM {{ source('salesforce', 'lead') }}
WHERE id IS NOT NULL
