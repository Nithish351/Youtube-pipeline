# Airflow Setup Guide for Windows

## Issue
Apache Airflow 3.1.7 is not fully compatible with Windows out of the box due to missing Unix-specific modules (e.g., `fcntl`).

## Solutions

### Option 1: Use WSL2 (Recommended for Development)
**Install WSL2 and run Airflow in Linux:**

```bash
# In WSL2 terminal
cd /mnt/c/youtube-pipeline

# Install python3-pip, python3-dev (if needed)
sudo apt update
sudo apt install python3-pip python3-dev

# Reinstall packages in WSL
pip install google-api-python-client pandas psycopg2 apache-airflow

# Initialize Airflow
python -m airflow db migrate

# Create admin user
python create_airflow_user.py

# Start services
python -m airflow webserver --port 8080 &
python -m airflow scheduler &
```

Access UI: http://localhost:8080

---

### Option 2: Use Docker
**Run Airflow in isolated containers:**

Create `docker-compose.yml`:
```yaml
version: '3.8'
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: airflow
      POSTGRES_PASSWORD: airflow
      POSTGRES_DB: airflow
    ports:
      - "5432:5432"

  webserver:
    image: apache/airflow:2.8.0
    environment:
      AIRFLOW_HOME: /airflow
      AIRFLOW__CORE__DAGS_FOLDER: /airflow/dags
      AIRFLOW__CORE__EXECUTOR: LocalExecutor
      AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: postgresql+psycopg2://airflow:airflow@postgres:5432/airflow
    ports:
      - "8080:8080"
    volumes:
      - ./airflow:/airflow
      - ./scripts:/airflow/scripts
      - ./data:/airflow/data
    command: webserver
    depends_on:
      - postgres

  scheduler:
    image: apache/airflow:2.8.0
    environment:
      AIRFLOW_HOME: /airflow
      AIRFLOW__CORE__DAGS_FOLDER: /airflow/dags
      AIRFLOW__CORE__EXECUTOR: LocalExecutor
      AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: postgresql+psycopg2://airflow:airflow@postgres:5432/airflow
    volumes:
      - ./airflow:/airflow
      - ./scripts:/airflow/scripts
      - ./data:/airflow/data
    command: scheduler
    depends_on:
      - postgres
```

Then:
```bash
docker-compose up -d
```

Access UI: http://localhost:8080
Credentials: `airflow` / `airflow`

---

### Option 3: Downgrade to Airflow 2.8.0 (Best for Windows)
**Use an older, more stable version:**

```bash
pip uninstall apache-airflow
pip install apache-airflow==2.8.0

python -m airflow db init
python -m airflow users create \
    --username admin \
    --password admin \
    --firstname user \
    --lastname admin \
    --role Admin \
    --email admin@example.com

python -m airflow webserver --port 8080 &
python -m airflow scheduler &
```

This version has better Windows support and the commands will work as expected.

---

### Option 4: Use Python Scripts Only (No Airflow)
**For now, run the ETL pipeline manually:**

```bash
# Run full pipeline
python scripts/extract.py
python scripts/transform.py
python scripts/load.py

# Or use Windows Task Scheduler or similar to automate

You can set up scheduled jobs using Windows Task Scheduler instead of Airflow.
```

---

## Recommendation for Your Setup

1. **For Development**: Use WSL2 + current Airflow version
2. **For Production**: Use Docker
3. **For Simplicity**: Downgrade to Airflow 2.8.0

## Upgrading to Airflow 2.8.0 (Easiest Option)

```bash
pip uninstall apache-airflow -y
pip install apache-airflow==2.8.0
python -m airflow db init
```

Then you can use the CLI commands as documented in the README.
