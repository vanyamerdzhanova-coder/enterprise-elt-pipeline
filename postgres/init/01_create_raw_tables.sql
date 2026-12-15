
-- ==========================================
-- ENTERPRISE ELT PIPELINE
-- PostgreSQL Raw Layer Initialization
-- Source: Salesforce
-- ==========================================

BEGIN;

CREATE SCHEMA IF NOT EXISTS raw;


-- ==========================================
-- ACCOUNT
-- ==========================================

CREATE TABLE IF NOT EXISTS raw.account (
    id VARCHAR(18) PRIMARY KEY,
    name TEXT,
    type TEXT,
    industry TEXT,
    billingcity TEXT,
    billingcountry TEXT,
    createddate TIMESTAMPTZ,
    lastmodifieddate TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    annualrevenue NUMERIC(18,2),
    numberofemployees INTEGER,
    ownerid VARCHAR(18)
);


-- ==========================================
-- OPPORTUNITY
-- ==========================================

CREATE TABLE IF NOT EXISTS raw.opportunity (
    id VARCHAR(18) PRIMARY KEY,
    name TEXT,
    accountid VARCHAR(18),
    stagename TEXT,
    amount NUMERIC(18,2),
    closedate DATE,
    createddate TIMESTAMPTZ,
    lastmodifieddate TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    probability NUMERIC(5,2),
    leadsource TEXT,
    ownerid VARCHAR(18),
    isclosed BOOLEAN,
    iswon BOOLEAN
);


-- ==========================================
-- CONTACT
-- ==========================================

CREATE TABLE IF NOT EXISTS raw.contact (
    id TEXT PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    account_id TEXT,
    email TEXT,
    phone TEXT,
    title TEXT,
    department TEXT,
    lead_source TEXT,
    owner_id TEXT,
    created_date TIMESTAMPTZ,
    last_modified_date TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);


-- ==========================================
-- LEAD
-- ==========================================

CREATE TABLE IF NOT EXISTS raw.lead (
    id TEXT PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    company TEXT,
    title TEXT,
    email TEXT,
    phone TEXT,
    status TEXT,
    industry TEXT,
    lead_source TEXT,
    rating TEXT,
    is_converted BOOLEAN,
    converted_date DATE,
    converted_account_id TEXT,
    converted_contact_id TEXT,
    converted_opportunity_id TEXT,
    owner_id TEXT,
    created_date TIMESTAMPTZ,
    last_modified_date TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

COMMIT;
