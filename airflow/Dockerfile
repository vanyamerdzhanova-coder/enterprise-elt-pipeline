
FROM apache/airflow:2.10.5

USER root

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        git \
        curl \
        ca-certificates \
        xz-utils && \
    rm -rf /var/lib/apt/lists/*

# Install Node.js and Salesforce CLI
COPY --from=node:22-bookworm-slim /usr/local/ /usr/local/

RUN npm install --global @salesforce/cli

USER airflow

RUN pip install --no-cache-dir \
    "dbt-snowflake>=1.9,<1.11" \
    "dbt-postgres>=1.9,<1.11" \
    "snowflake-connector-python" \
    "python-dotenv" \
    "pandas" \
    "psycopg[binary]"
