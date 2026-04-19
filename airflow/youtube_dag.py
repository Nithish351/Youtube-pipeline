from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import subprocess

def extract():
    subprocess.run(["python", "scripts/extract.py"])

def transform():
    subprocess.run(["python", "scripts/transform.py"])

def load():
    subprocess.run(["python", "scripts/load.py"])

default_args = {
    "owner": "kumaran",
    "start_date": datetime(2024, 1, 1),
    "retries": 1
}

with DAG(
    "youtube_pipeline",
    default_args=default_args,
    schedule_interval="@hourly",
    catchup=False
) as dag:

    t1 = PythonOperator(task_id="extract", python_callable=extract)
    t2 = PythonOperator(task_id="transform", python_callable=transform)
    t3 = PythonOperator(task_id="load", python_callable=load)

    t1 >> t2 >> t3