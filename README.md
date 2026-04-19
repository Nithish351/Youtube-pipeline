# YouTube Data Pipeline

An ETL (Extract, Transform, Load) pipeline for collecting and processing YouTube data using Apache Airflow.

## Project Structure

```
youtube-data-pipeline/
├── data/
│   ├── raw/                    # Raw data from YouTube API
│   └── processed/              # Cleaned and transformed data
├── scripts/
│   ├── extract.py              # YouTube API data extraction
│   ├── transform.py            # Data cleaning and transformation
│   └── load.py                 # Database loading
├── airflow/
│   └── youtube_dag.py          # Airflow DAG definition
├── dashboard/                  # Dashboard assets
├── config/
│   ├── config.py               # Configuration management
│   └── .env.example            # Environment variables template
└── README.md                   # This file
```

## Setup

### 1. Install Dependencies
```bash
pip install google-api-python-client pandas psycopg2 apache-airflow python-dotenv
```

### 2. Configure Environment
Copy `.env.example` to `.env` and update with your credentials:
```bash
cp config/.env.example .env
```

Required environment variables:
- `YOUTUBE_API_KEY`: Your YouTube Data API v3 key
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`: PostgreSQL credentials

### 3. Set Up Database
Create a PostgreSQL database:
```sql
CREATE DATABASE youtube_db;
```

## Usage

### Run Extraction
```bash
python scripts/extract.py
```

### Run Transformation
```bash
python scripts/transform.py
```

### Run Load
```bash
python scripts/load.py
```

### Run Complete Pipeline (Manual)
```bash
python scripts/extract.py && python scripts/transform.py && python scripts/load.py
```

### Run with Apache Airflow
1. Initialize Airflow:
```bash
airflow db init
```

2. Create an admin user:
```bash
airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@example.com
```

3. Start the Airflow webserver:
```bash
airflow webserver --port 8080
```

4. In another terminal, start the scheduler:
```bash
airflow scheduler
```

5. Access Airflow UI at `http://localhost:8080`

## Pipeline Flow

1. **Extract**: Queries YouTube API for videos matching specified criteria
2. **Transform**: Cleans data, standardizes formats, removes duplicates
3. **Load**: Inserts processed data into PostgreSQL database

## Configuration

All configuration is managed through `config/config.py` and environment variables. Modify values as needed for your environment.

## Logging

Logs are written to stdout and configured via `LOG_LEVEL` environment variable.

## Future Enhancements

- [ ] Add dashboard visualization
- [ ] Implement error monitoring and alerting
- [ ] Add data validation checks
- [ ] Implement incremental loading
- [ ] Add API rate limiting and retry logic
