"""
Configuration settings for YouTube Data Pipeline
"""

import os
from dotenv import load_dotenv

load_dotenv()

# YouTube API Configuration
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "AIzaSyDlwspbfyYc-ldvxGMSJ2LV6OfxXEJx7MI")
YOUTUBE_API_VERSION = "v3"

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "youtube_db")

# Data Paths
RAW_DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/raw"))
PROCESSED_DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/processed"))

# Airflow Configuration
AIRFLOW_HOME = os.getenv("AIRFLOW_HOME", os.path.expanduser("~/airflow"))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../logs"))
