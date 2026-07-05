from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator

from scripts.run_ingestion import run_ingestion_pipeline
from scripts.load_raw_to_snowflake import load_all_raw_data_to_snowflake
from scripts.transform_raw_to_staging import transform_raw_to_staging
from scripts.transform_staging_to_mart import transform_staging_to_mart


with DAG(
    dag_id="etl_ingestion_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["etl", "minio", "snowflake", "mart"],
) as dag:

    run_ingestion_task = PythonOperator(
        task_id="run_raw_ingestion",
        python_callable=run_ingestion_pipeline,
    )

    load_raw_to_snowflake_task = PythonOperator(
        task_id="load_raw_to_snowflake",
        python_callable=load_all_raw_data_to_snowflake,
    )

    transform_raw_to_staging_task = PythonOperator(
        task_id="transform_raw_to_staging",
        python_callable=transform_raw_to_staging,
    )

    transform_staging_to_mart_task = PythonOperator(
        task_id="transform_staging_to_mart",
        python_callable=transform_staging_to_mart,
    )

    run_ingestion_task >> load_raw_to_snowflake_task >> transform_raw_to_staging_task >> transform_staging_to_mart_task