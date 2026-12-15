
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent

DATA_DIR = ROOT / "data" / "raw"
STATE_FILE = ROOT / "state" / "salesforce_state.json"

ORG_ALIAS = "dev-org"

OBJECTS = {
    "Account": [
        "Id", "Name", "Industry", "Type", "BillingCountry",
        "AnnualRevenue", "NumberOfEmployees", "OwnerId",
        "CreatedDate", "LastModifiedDate",
    ],

    "Opportunity": [
        "Id", "Name", "AccountId", "StageName", "Amount",
        "CloseDate", "Probability", "LeadSource", "OwnerId",
        "IsClosed", "IsWon", "CreatedDate", "LastModifiedDate",
    ],

    "Contact": [
        "Id", "FirstName", "LastName", "AccountId",
        "Email", "Phone", "Title", "Department",
        "LeadSource", "OwnerId",
        "CreatedDate", "LastModifiedDate",
    ],

    "Lead": [
        "Id", "FirstName", "LastName", "Company",
        "Title", "Email", "Phone", "Status",
        "Industry", "LeadSource", "Rating",
        "IsConverted", "ConvertedDate",
        "ConvertedAccountId", "ConvertedContactId",
        "ConvertedOpportunityId", "OwnerId",
        "CreatedDate", "LastModifiedDate",
    ],
}


# ==========================================
# SALESFORCE CLI CONNECTION
# ==========================================

def find_sf_cli():
    """Find Salesforce CLI on Windows or Linux."""

    cli = shutil.which("sf.cmd") or shutil.which("sf")

    if not cli:
        raise RuntimeError(
            "Salesforce CLI not found. "
            "Check that Salesforce CLI is installed."
        )

    return cli


def run_sf_query(query):
    """Execute SOQL using Salesforce CLI."""

    cli = find_sf_cli()

    command = [
        cli,
        "data",
        "query",
        "--query",
        query,
        "--target-org",
        ORG_ALIAS,
        "--json",
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        shell=False,
        check=True,
    )

    response = json.loads(result.stdout)

    if response.get("status") != 0:
        raise RuntimeError(
            f"Salesforce query failed: "
            f"{response.get('message')}"
        )

    return response.get("result", {}).get("records", [])


# ==========================================
# STATE MANAGEMENT
# ==========================================

def load_state():

    if STATE_FILE.exists():
        return json.loads(
            STATE_FILE.read_text(encoding="utf-8")
        )

    return {}


def save_state(state):

    STATE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    STATE_FILE.write_text(
        json.dumps(state, indent=2),
        encoding="utf-8",
    )


# ==========================================
# DATA EXTRACTION
# ==========================================

def extract(obj, fields, since, run_started):

    query = f"SELECT {', '.join(fields)} FROM {obj}"

    conditions = []

    if since:
        conditions.append(
            f"LastModifiedDate >= {since}"
        )

    # Upper bound avoids skipping records
    # modified during extraction.
    conditions.append(
        f"LastModifiedDate < {run_started}"
    )

    query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY LastModifiedDate, Id"

    print(f"Extracting {obj}...")

    records = run_sf_query(query)

    if not records:
        return pd.DataFrame(columns=fields)

    df = pd.DataFrame(records)

    df = df.drop(
        columns=["attributes"],
        errors="ignore",
    )

    return df.reindex(columns=fields)


# ==========================================
# MAIN ELT PROCESS
# ==========================================

def main():

    print("Starting Salesforce ELT...")
    print(f"Using Salesforce org: {ORG_ALIAS}")

    try:
        cli = find_sf_cli()

        print(f"Salesforce CLI found: {cli}")

        # Verify Salesforce connection
        run_sf_query(
            "SELECT Id FROM Account LIMIT 1"
        )

        print("Salesforce CLI connection successful!")

    except Exception as error:
        print(f"Connection failed: {error}")
        raise

    state = load_state()

    run_started = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    failed_objects = []

    for obj, fields in OBJECTS.items():

        since = state.get(obj)

        mode = (
            f"Incremental load since {since}"
            if since
            else "Full load"
        )

        print(f"\nObject: {obj}")
        print(f"Mode: {mode}")

        try:
            df = extract(
                obj,
                fields,
                since,
                run_started,
            )

            print(f"Records retrieved: {len(df)}")

            if not df.empty:

                stamp = (
                    run_started
                    .replace(":", "")
                    .replace("-", "")
                )

                output_path = (
                    DATA_DIR / f"{obj}_{stamp}.csv"
                )

                df.to_csv(
                    output_path,
                    index=False,
                    encoding="utf-8",
                )

                print(f"Saved: {output_path}")

            else:
                print(f"No new records for {obj}")

            # Update checkpoint after success
            state[obj] = run_started

            save_state(state)

            print(f"{obj} extraction completed.")

        except Exception as error:

            print(
                f"Error extracting {obj}: {error}"
            )

            print("Checkpoint not updated.")

            failed_objects.append(obj)

    print("\n" + "=" * 45)
    print("SALESFORCE EXTRACTION SUMMARY")
    print("=" * 45)

    if failed_objects:

        print("Extraction completed with errors.")

        print(
            "Failed objects:",
            ", ".join(failed_objects)
        )

    else:
        print("All objects extracted successfully.")

    print(f"Raw data directory: {DATA_DIR}")
    print(f"State file: {STATE_FILE}")

    print("=" * 45)

    # Make Airflow detect extraction failures
    if failed_objects:
        raise RuntimeError(
            "Salesforce extraction failed for: "
            + ", ".join(failed_objects)
        )


if __name__ == "__main__":
    main()
