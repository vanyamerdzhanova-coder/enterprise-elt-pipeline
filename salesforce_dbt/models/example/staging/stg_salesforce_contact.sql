
{{ config(materialized='view', schema='staging') }}

SELECT
    id AS contact_id,
    first_name,
    last_name,
    CONCAT_WS(' ', first_name, last_name) AS full_name,
    account_id,
    email,
    phone,
    title,
    department,
    lead_source,
    owner_id,
    created_date AS created_at,
    last_modified_date AS last_modified_at,
    loaded_at
FROM {{ source('salesforce', 'contact') }}
WHERE id IS NOT NULL
