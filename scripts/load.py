import pandas as pd
import logging

logging.basicConfig(level="INFO")
logger = logging.getLogger(__name__)

# Load processed data
df = pd.read_csv("data/processed/videos.csv")

logger.info(f"✓ Loaded {len(df)} records from processed data")
logger.info("\n=== DATA PREVIEW ===")
logger.info(f"\n{df.to_string()}")

logger.info("\n=== SUMMARY STATISTICS ===")
logger.info(f"Total videos: {len(df)}")
logger.info(f"Channels: {df['channel_title'].nunique()}")
logger.info(f"Avg title length: {df['title_length'].mean():.1f}")
logger.info(f"Date range: {df['published_at'].min()} to {df['published_at'].max()}")

try:
    import psycopg2
    
    # Try to connect to database
    try:
        conn = psycopg2.connect(
            dbname="youtube_db",
            user="postgres",
            password="yourpassword",
            host="localhost"
        )
        cursor = conn.cursor()
        
        # Create table if it doesn't exist
        create_table = """
        CREATE TABLE IF NOT EXISTS youtube_videos (
            video_id VARCHAR(255) PRIMARY KEY,
            title TEXT,
            channel_title VARCHAR(255),
            description TEXT,
            published_at TIMESTAMP
        )
        """
        cursor.execute(create_table)
        
        # Insert data
        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO youtube_videos VALUES (%s,%s,%s,%s,%s)
                ON CONFLICT (video_id) DO NOTHING;
            """, (row['video_id'], row['title'], row['channel_title'], 
                  row['description'], row['published_at']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✓ Successfully loaded data into PostgreSQL database")
        
    except psycopg2.OperationalError:
        logger.warning("⚠ PostgreSQL database not available (skipping database load)")
        logger.info("   To use database, ensure PostgreSQL is running and configured in scripts/load.py")
        
except ImportError:
    logger.warning("⚠ psycopg2 not installed (database load skipped)")

logger.info("\n=== ETL PIPELINE COMPLETE ===")
