
{{ config(materialized='view', schema='staging') }}

SELECT
    id AS opportunity_id,
    name AS opportunity_name,
    accountid AS account_id,
    stagename AS stage_name,
    amount AS amount,
    closedate AS close_date,
    probability AS probability,
    leadsource AS lead_source,
    ownerid AS owner_id,
    isclosed AS is_closed,
    iswon AS is_won,
    createddate AS created_at,
    lastmodifieddate AS last_modified_at,
    loaded_at AS loaded_at
FROM {{ source('salesforce', 'opportunity') }}
WHERE id IS NOT NULL

