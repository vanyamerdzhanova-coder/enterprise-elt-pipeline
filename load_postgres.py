
from pathlib import Path
import os

import pandas as pd
import psycopg
from dotenv import load_dotenv


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data" / "raw"

TABLES = {
    "Account": {
        "table": "account",
        "columns": [
            "id", "name", "industry", "type",
            "billingcountry", "annualrevenue",
            "numberofemployees", "ownerid",
            "createddate", "lastmodifieddate",
        ],
    },

    "Opportunity": {
        "table": "opportunity",
        "columns": [
            "id", "name", "accountid", "stagename",
            "amount", "closedate", "probability",
            "leadsource", "ownerid", "isclosed",
            "iswon", "createddate", "lastmodifieddate",
        ],
    },

    "Contact": {
        "table": "contact",
        "columns": [
            "id", "first_name", "last_name",
            "account_id", "email", "phone",
            "title", "department", "lead_source",
            "owner_id", "created_date",
            "last_modified_date",
        ],
    },

    "Lead": {
        "table": "lead",
        "columns": [
            "id", "first_name", "last_name",
            "company", "title", "email", "phone",
            "status", "industry", "lead_source",
            "rating", "is_converted", "converted_date",
            "converted_account_id",
            "converted_contact_id",
            "converted_opportunity_id",
            "owner_id", "created_date",
            "last_modified_date",
        ],
    },
}


# ==========================================
# COLUMN MAPPING
# ==========================================

COLUMN_MAPPING = {
    "firstname": "first_name",
    "lastname": "last_name",
    "accountid": "account_id",
    "leadsource": "lead_source",
    "ownerid": "owner_id",
    "createddate": "created_date",
    "lastmodifieddate": "last_modified_date",
    "isconverted": "is_converted",
    "converteddate": "converted_date",
    "convertedaccountid": "converted_account_id",
    "convertedcontactid": "converted_contact_id",
    "convertedopportunityid": "converted_opportunity_id",
}


# ==========================================
# DATA LOADING
# ==========================================

def load_object(conn, object_name, config):

    files = sorted(
        DATA_DIR.glob(f"{object_name}_*.csv")
    )

    if not files:
        print(f"No CSV files found for {object_name}")
        return

    frames = [
        pd.read_csv(file, dtype=str, keep_default_na=False)
        for file in files
    ]

    df = pd.concat(frames, ignore_index=True)

    df.columns = df.columns.str.lower()

    df = df.replace("", None)

    # Map Contact and Lead column names
    if object_name in ["Contact", "Lead"]:

        df = df.rename(columns=COLUMN_MAPPING)

        modified_column = "last_modified_date"

    else:

        modified_column = "lastmodifieddate"

    # Validate expected columns
    columns = config["columns"]

    missing_columns = [
        column for column in columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{object_name}: Missing columns: "
            + ", ".join(missing_columns)
        )

    # Convert modification timestamp
    df[modified_column] = pd.to_datetime(
        df[modified_column],
        utc=True,
        errors="coerce",
    )

    if df["id"].isna().any():
        raise ValueError(
            f"{object_name}: Missing record ID"
        )

    if df[modified_column].isna().any():
        raise ValueError(
            f"{object_name}: Invalid modification timestamp"
        )

    # Keep the latest version of each record
    df = df.sort_values(
        modified_column,
        kind="stable",
    )

    df = df.drop_duplicates(
        subset=["id"],
        keep="last",
    )

    df = df.reindex(columns=columns)

    # Convert timestamp columns
    for column in [
        "createddate",
        "lastmodifieddate",
        "created_date",
        "last_modified_date",
    ]:

        if column in df.columns:

            df[column] = pd.to_datetime(
                df[column],
                utc=True,
                errors="coerce",
            )

    # Convert date columns
    for column in [
        "closedate",
        "converted_date",
    ]:

        if column in df.columns:

            df[column] = pd.to_datetime(
                df[column],
                errors="coerce",
            ).dt.date

    # Convert numeric columns
    for column in [
        "annualrevenue",
        "numberofemployees",
        "amount",
        "probability",
    ]:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce",
            )

    # Convert boolean columns
    for column in [
        "isclosed",
        "iswon",
        "is_converted",
    ]:

        if column in df.columns:

            df[column] = (
                df[column]
                .astype("string")
                .str.lower()
                .map({
                    "true": True,
                    "false": False,
                    "1": True,
                    "0": False,
                })
            )

    # Convert missing values to SQL NULL
    df = df.astype(object).where(
        pd.notna(df),
        None,
    )

    table = config["table"]

    col_sql = ", ".join(columns)

    placeholders = ", ".join(
        ["%s"] * len(columns)
    )

    updates = ", ".join(
        f"{column} = EXCLUDED.{column}"
        for column in columns
        if column != "id"
    )

    # Insert new records or update existing records
    sql = f"""
        INSERT INTO raw.{table} ({col_sql})
        VALUES ({placeholders})

        ON CONFLICT (id) DO UPDATE SET
            {updates},
            loaded_at = CURRENT_TIMESTAMP

        WHERE raw.{table}.{modified_column} IS NULL
           OR EXCLUDED.{modified_column} >=
              raw.{table}.{modified_column}
    """

    rows = list(
        df.itertuples(
            index=False,
            name=None,
        )
    )

    with conn.cursor() as cur:

        cur.executemany(sql, rows)

    print(
        f"{object_name}: "
        f"processed {len(rows)} unique records"
    )


# ==========================================
# MAIN PROCESS
# ==========================================

def main():

    print("Starting PostgreSQL loading...")

    with psycopg.connect(
        host=os.getenv(
            "POSTGRES_HOST",
            "localhost",
        ),
        port=5432,
        dbname="enterprise_elt",
        user="elt_user",
        password=os.environ["POSTGRES_PASSWORD"],
    ) as conn:

        for object_name, config in TABLES.items():

            load_object(
                conn,
                object_name,
                config,
            )

    print("PostgreSQL loading completed!")


if __name__ == "__main__":
    main()
