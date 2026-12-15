
# Enterprise Salesforce ELT Pipeline

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694B?logo=dbt&logoColor=white)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-2.10.5-017CEE)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Salesforce](https://img.shields.io/badge/Salesforce-00A1E0?logo=salesforce&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811)

## 1. Project Overview

An end-to-end Data Engineering portfolio project designed to extract,
load, transform, validate, and visualize Salesforce CRM data using
a containerized ELT architecture.

The pipeline integrates four Salesforce objects into PostgreSQL,
transforms raw operational data into analytics-ready dimensional
models using dbt, orchestrates workflows with Apache Airflow,
and delivers interactive business insights through Power BI.

The project demonstrates practical data engineering concepts,
including incremental ingestion, watermark-based processing,
idempotent loading, dimensional modeling, automated data quality
testing, and workflow orchestration.

**Project status:** V1 — Functional and locally validated.

## 2. Architecture
![Enterprise Salesforce ELT Architecture](docs/architecture.png)

```mermaid
flowchart TD
    SF[Salesforce CRM]
    EX[Python Incremental Extraction]
    CSV[CSV Landing Layer]
    LOAD[Python PostgreSQL Loader]
    RAW[PostgreSQL Raw Layer]
    STG[dbt Staging Layer]
    MARTS[dbt Analytics Marts]
    BI[Power BI Reports]
    AF[Apache Airflow]
    STATE[JSON Watermark State]
    TEST[dbt Data Quality Tests]

    SF --> EX
    EX --> CSV
    EX <--> STATE
    CSV --> LOAD
    LOAD --> RAW
    RAW --> STG
    STG --> MARTS
    MARTS --> BI
    MARTS --> TEST

    AF -. Orchestrates .-> EX
    AF -. Orchestrates .-> LOAD
    AF -. Orchestrates .-> STG
    AF -. Orchestrates .-> TEST
```

The architecture follows the ELT (Extract, Load, Transform)
approach, where source data is loaded into PostgreSQL before
business transformations are applied using dbt.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Salesforce CRM | Source system |
| Salesforce CLI | OAuth authentication and SOQL queries |
| Python | Data extraction and loading |
| pandas | Data processing and CSV handling |
| psycopg | PostgreSQL connectivity |
| PostgreSQL 16 | Analytical data storage |
| SQL | Data transformation and validation |
| dbt | Analytics engineering and data quality |
| Apache Airflow 2.10.5 | Workflow orchestration |
| Docker | Containerized development environment |
| Power BI | Business intelligence and visualization |
| DAX | Business metrics and analytical calculations |
| Git | Version control |

## 4. Key Engineering Features

- End-to-end ELT pipeline
- Integration of four Salesforce CRM objects
- Incremental extraction using LastModifiedDate
- Persistent JSON-based watermark state
- CSV-based data landing layer
- Data deduplication using Salesforce record IDs
- PostgreSQL UPSERT operations
- Primary key constraints
- Idempotent record loading
- Layered data architecture
- Dimensional data modeling
- Automated dbt data quality tests
- Airflow workflow orchestration
- Automated PostgreSQL schema initialization
- Environment-based credential management
- Interactive Power BI analytics

## 5. Source Data

The pipeline extracts data from four Salesforce objects.

| Object | Description |
|---|---|
| Account | Customer and organization information |
| Opportunity | Sales opportunities and pipeline information |
| Contact | Customer contacts and account relationships |
| Lead | Potential customers and conversion information |

All business records used in this project are synthetic
demonstration data.

## 6. Incremental Data Extraction

The extraction process uses Salesforce LastModifiedDate
as a watermark to identify new and modified records.

The workflow:

1. Reads the previous extraction watermark.
2. Captures the current extraction boundary.
3. Executes incremental SOQL queries through Salesforce CLI.
4. Exports extracted records into CSV files.
5. Updates the local extraction state.

Watermarks are stored in:

    state/salesforce_state.json

Extracted files are stored in:

    data/raw/

This approach reduces unnecessary full data extraction.

The current implementation uses extraction-level checkpoints.
Coordinating checkpoint advancement with successful database
loading is planned as a future reliability improvement.

## 7. Data Loading Strategy

Python loads extracted CSV files into PostgreSQL.

The loading process includes:

- Column mapping and data type conversion
- Record ID validation
- Timestamp validation
- Deduplication
- Primary key enforcement
- PostgreSQL INSERT ON CONFLICT operations
- Timestamp-aware record updates

Existing records are updated instead of being duplicated.

Repeated pipeline executions were validated to confirm that
the number of unique business records remained unchanged
when no source changes occurred.

## 8. Data Architecture

The PostgreSQL database is organized into three logical layers.

| Layer | Purpose | Materialization |
|---|---|---|
| raw | Source-aligned operational records | Tables |
| staging | Standardized and cleaned data | Views |
| marts | Analytics-ready business models | Tables |

### Raw Layer

- raw.account
- raw.opportunity
- raw.contact
- raw.lead

### Staging Layer

- stg_salesforce_accounts
- stg_salesforce_opportunities
- stg_salesforce_contact
- stg_salesforce_lead

### Analytics Marts

- dim_account
- dim_contact
- fct_opportunity
- fct_lead

## 9. Dimensional Data Modeling

The analytics layer contains two dimension tables and
two fact tables.

| Model | Type | Grain |
|---|---|---|
| dim_account | Dimension | One row per account |
| dim_contact | Dimension | One row per contact |
| fct_opportunity | Fact | One row per opportunity |
| fct_lead | Fact | One row per lead |

Account information provides a shared analytical context
for opportunities and contacts.

Lead analytics is modeled independently to support lead
status and conversion analysis.

```mermaid
erDiagram
    DIM_ACCOUNT ||--o{ DIM_CONTACT : relates_to
    DIM_ACCOUNT ||--o{ FCT_OPPORTUNITY : relates_to

    DIM_ACCOUNT {
        string account_id PK
        string account_name
        string industry
        string billing_country
    }

    DIM_CONTACT {
        string contact_id PK
        string account_id FK
        string full_name
        string department
    }

    FCT_OPPORTUNITY {
        string opportunity_id PK
        string account_id FK
        decimal amount
        string stage_name
        boolean is_won
    }

    FCT_LEAD {
        string lead_id PK
        string lead_status
        string lead_source
        boolean is_converted
        int converted_lead_count
    }
```

The models represent the current state of CRM records.
Historical dimension tracking is planned for V2.

## 10. Data Quality and Testing

Data quality is validated using dbt automated tests.

Implemented test categories include:

- Primary key uniqueness
- Required field validation
- Referential integrity checks
- Accepted value validation

Relationship tests are configured with warning severity
where appropriate.

### Validation Results

| Metric | Result |
|---|---:|
| dbt staging models | 4 |
| dbt analytics marts | 4 |
| Total dbt models | 8 |
| Automated data quality tests | 17 |
| Passed tests | 17 |
| Warnings | 0 |
| Errors | 0 |

## 11. Workflow Orchestration

Apache Airflow orchestrates the pipeline through a DAG
named:

    salesforce_dbt_pipeline

The workflow consists of four sequential tasks.

```mermaid
flowchart LR
    A[extract_salesforce]
    B[load_postgres]
    C[run_dbt]
    D[test_dbt]

    A --> B --> C --> D
```

| Task | Responsibility |
|---|---|
| extract_salesforce | Incremental Salesforce extraction |
| load_postgres | Load and update PostgreSQL records |
| run_dbt | Build staging and analytics models |
| test_dbt | Execute automated data quality tests |

The DAG currently supports manual execution through
the Airflow UI.

Scheduled execution, advanced retry policies, alerting,
and monitoring are planned for future versions.

## 12. Business Intelligence

Power BI connects to the PostgreSQL analytics marts
using Import mode.

The report contains three interactive analytical pages
and 19 DAX measures.

### Sales Overview

Provides visibility into:

- Total accounts
- Total opportunities
- Open pipeline value
- Won revenue
- Opportunity win rate
- Sales pipeline by stage
- Opportunity-level details

### Lead Analytics

Provides insights into:

- Total leads
- Converted and unconverted leads
- Lead conversion rate
- Average days to convert
- Lead status distribution
- Lead source distribution

### Accounts & Contacts

Provides insights into:

- Total accounts
- Total contacts
- Accounts with contacts
- Average contacts per account
- Contact coverage rate
- Account distribution by industry and country

The reports include interactive filters, KPI cards,
charts, and detailed business tables.

## 13. Project Structure

    enterprise-elt-pipeline/
    |
    |-- airflow/
    |   |-- dags/
    |   |   `-- dbt_pipeline.py
    |   |-- dbt_config/
    |   |   `-- profiles.yml
    |   |-- Dockerfile
    |   `-- docker-compose.yaml
    |
    |-- postgres/
    |   |-- init/
    |   |   `-- 01_create_raw_tables.sql
    |   `-- docker-compose.yaml
    |
    |-- salesforce_dbt/
    |   |-- models/
    |   |   `-- example/
    |   |       |-- staging/
    |   |       `-- marts/
    |   |-- macros/
    |   `-- dbt_project.yml
    |
    |-- docs/
    |-- powerbi/
    |   `-- screenshots/
    |
    |-- extract_salesforce.py
    |-- load_postgres.py
    |-- requirements.txt
    |-- .env.example
    |-- .gitignore
    `-- README.md

Local credentials, extracted data, authentication files,
runtime logs, and incremental state are excluded from
version control.

## 14. Installation and Setup

### Prerequisites

- Git
- Docker Desktop
- Docker Compose
- Salesforce Developer Edition or an authorized Salesforce org
- Salesforce CLI for local authentication
- Power BI Desktop for report development

### Step 1: Configure Environment Variables

From the repository root, copy the example configuration.

```powershell
Copy-Item .env.example .env
```

Set POSTGRES_PASSWORD to a secure local password.

The current Salesforce extractor uses the org alias
dev-org.

Salesforce authentication is handled through Salesforce
CLI OAuth rather than hardcoded credentials.

### Step 2: Start PostgreSQL

From the repository root:

```powershell
docker compose --env-file .env -f postgres/docker-compose.yaml up -d
```

PostgreSQL configuration:

| Setting | Value |
|---|---|
| Host | localhost |
| Port | 5432 |
| Database | enterprise_elt |
| User | elt_user |

The initialization SQL script automatically creates
the raw schema and source tables when PostgreSQL starts
with a new, empty data volume.

### Step 3: Start Airflow

```powershell
docker compose -f airflow/docker-compose.yaml up -d --build
```

Open the Airflow UI:

    http://localhost:8080

The project uses Airflow standalone for local development.

### Step 4: Authenticate Salesforce

Authenticate the local Salesforce CLI:

```powershell
sf.cmd org login web --alias dev-org
```

Authenticate the Salesforce CLI inside the Airflow
container using the device login flow:

```powershell
docker compose -f airflow/docker-compose.yaml exec airflow sf org login device --alias dev-org
```

Follow the authentication instructions provided by
Salesforce CLI.

Verify the container authentication:

```powershell
docker compose -f airflow/docker-compose.yaml exec airflow sf org list
```

### Step 5: Execute the Pipeline

Open the Airflow UI and trigger:

    salesforce_dbt_pipeline

Wait for all four tasks to complete successfully.

### Step 6: Run dbt Manually

```powershell
docker compose -f airflow/docker-compose.yaml exec airflow dbt run --project-dir /opt/project/salesforce_dbt --profiles-dir /opt/airflow/dbt_config --profile postgres_elt --target docker
```

Run the automated tests:

```powershell
docker compose -f airflow/docker-compose.yaml exec airflow dbt test --project-dir /opt/project/salesforce_dbt --profiles-dir /opt/airflow/dbt_config --profile postgres_elt --target docker
```

### Step 7: Connect Power BI

Connect Power BI Desktop to PostgreSQL using:

- Server: localhost:5432
- Database: enterprise_elt
- Authentication: Database credentials
- Connectivity mode: Import

Select the analytics marts and configure the report
relationships and business measures.

Refresh the Power BI report after successful pipeline
execution.

### Setup Note

The current pipeline has been validated in an existing
local Docker environment.

A fully reproducible clean Docker build with optimized
and pinned dependencies remains a future improvement.

## 15. Technical Validation

The following checks were completed successfully
in the local development environment.

| Validation | Result |
|---|---|
| Docker container availability | PASS |
| Salesforce authentication | PASS |
| PostgreSQL data validation | PASS |
| Incremental extraction | PASS |
| Duplicate prevention | PASS |
| dbt model execution | PASS |
| dbt data quality tests | PASS |
| Airflow DAG execution | PASS |
| Power BI refresh and filtering | PASS |
| Clean database schema initialization | PASS |
| Post-refactoring regression test | PASS |

### Demonstration Dataset

| Salesforce Object | Records |
|---|---:|
| Account | 6 |
| Opportunity | 5 |
| Contact | 5 |
| Lead | 5 |
| Total | 21 |

Repeated execution confirmed zero duplicate source IDs
in the raw tables.

The small dataset is intended for functional validation,
not performance benchmarking.

## 16. Security and Data Privacy

The project follows basic credential management
and data privacy practices.

- Environment variables are used for database credentials.
- Salesforce authentication is managed through CLI OAuth.
- Sensitive local files are excluded through .gitignore.
- Authentication directories are excluded from version control.
- Extracted data and incremental state are stored locally.
- PostgreSQL is exposed locally through the loopback interface.
- Business records are synthetic demonstration data.

The .env.example file documents configuration requirements
without including real credentials.

The environment is intended for local development,
not public-facing production deployment.

## 17. Current Limitations

V1 focuses on functional end-to-end integration.

Current limitations include:

- Manual Airflow DAG execution
- Small demonstration dataset
- Local JSON-based extraction state
- Extraction-level checkpoint advancement
- No source deletion synchronization
- No historical dimension tracking
- Full rebuild of analytics marts
- Manual Power BI refresh
- Limited operational monitoring
- No automated CI/CD pipeline
- Incomplete dependency pinning and clean-build validation

The current Dockerfile retains some legacy Snowflake
dependencies, although Snowflake is not part of the
active PostgreSQL pipeline.

## 18. Future Improvements — V2 Roadmap

### Reliability

- Advance watermarks only after successful loading
- Implement failure recovery and safe retries
- Improve pipeline logging
- Introduce execution audit tables
- Add monitoring and failure notifications

### Data Modeling

- Implement Slowly Changing Dimensions Type 2
- Introduce dbt snapshots
- Add incremental dbt models where appropriate
- Extend business-level data quality tests

### DevOps and Automation

- Configure scheduled Airflow execution
- Implement Python unit and integration tests
- Introduce GitHub Actions CI
- Optimize and pin Docker dependencies
- Validate clean environment reproducibility
- Improve secrets management

### Scalability

- Test with larger datasets
- Evaluate batch processing performance
- Optimize PostgreSQL indexes and queries
- Evaluate cloud deployment options

## 19. Project Outcomes

This project demonstrates practical experience in:

- Building an end-to-end ELT architecture
- Integrating CRM data into an analytical database
- Implementing incremental ingestion
- Designing idempotent record loading
- Developing dimensional data models
- Automating data quality validation
- Orchestrating multi-step data workflows
- Containerizing data engineering components
- Delivering business intelligence reports
- Documenting technical decisions and limitations

## Author

Vanya

Personal Data Engineering Portfolio Project | 2026
