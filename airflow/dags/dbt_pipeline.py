
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="salesforce_dbt_pipeline",
    description="Salesforce to PostgreSQL ELT pipeline with dbt",
    start_date=datetime(2026, 11, 1),
    schedule=None,
    catchup=False,
    tags=["salesforce", "postgresql", "dbt", "elt"],
) as dag:

    extract_salesforce = BashOperator(
        task_id="extract_salesforce",
        bash_command=(
            "python /opt/project/extract_salesforce.py"
        ),
    )

    load_postgres = BashOperator(
        task_id="load_postgres",
        bash_command=(
            "python /opt/project/load_postgres.py"
        ),
        env={
            "POSTGRES_HOST": "host.docker.internal",
        },
        append_env=True,
    )

    run_dbt = BashOperator(
        task_id="run_dbt",
        bash_command=(
            "cd /opt/project/salesforce_dbt && "
            "dbt run "
            "--profiles-dir /opt/airflow/dbt_config "
            "--profile postgres_elt "
            "--target docker"
        ),
    )

    test_dbt = BashOperator(
        task_id="test_dbt",
        bash_command=(
            "cd /opt/project/salesforce_dbt && "
            "dbt test "
            "--profiles-dir /opt/airflow/dbt_config "
            "--profile postgres_elt "
            "--target docker"
        ),
    )

    extract_salesforce >> load_postgres >> run_dbt >> test_dbt

