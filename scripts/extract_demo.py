"""
Extract demo data (no API key needed)
"""

import logging
import json
import os
from datetime import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config import RAW_DATA_PATH, LOG_LEVEL

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)


def extract_demo_data():
    """Generate demo YouTube video data"""
    demo_videos = [
        {
            "kind": "youtube#searchResult",
            "etag": "demo1",
            "id": {"kind": "youtube#video", "videoId": "dQw4w9WgXcQ"},
            "snippet": {
                "publishedAt": "2024-01-15T10:30:00Z",
                "title": "Python Tutorial - Learn Python Programming",
                "description": "Complete Python programming tutorial for beginners",
                "thumbnails": {"high": {"url": "https://example.com/img1.jpg"}},
                "channelTitle": "Tech Academy"
            }
        },
        {
            "kind": "youtube#searchResult",
            "etag": "demo2",
            "id": {"kind": "youtube#video", "videoId": "Bd0K7gqL9AY"},
            "snippet": {
                "publishedAt": "2024-01-16T14:20:00Z",
                "title": "Web Development with Python Django",
                "description": "Build web applications with Django framework",
                "thumbnails": {"high": {"url": "https://example.com/img2.jpg"}},
                "channelTitle": "Code Masters"
            }
        },
        {
            "kind": "youtube#searchResult",
            "etag": "demo3",
            "id": {"kind": "youtube#video", "videoId": "3tD5SBqIOeQ"},
            "snippet": {
                "publishedAt": "2024-01-17T09:15:00Z",
                "title": "Data Science with Python and Pandas",
                "description": "Analyze data and build machine learning models",
                "thumbnails": {"high": {"url": "https://example.com/img3.jpg"}},
                "channelTitle": "Data Science Pro"
            }
        }
    ]
    
    return demo_videos


def main():
    """Main extraction function (demo mode)"""
    logger.info("Running extraction in DEMO mode (no API key required)")
    
    data = extract_demo_data()
    
    os.makedirs(RAW_DATA_PATH, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"youtube_videos_{timestamp}.json"
    filepath = os.path.join(RAW_DATA_PATH, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)
    
    logger.info(f"✓ Extracted {len(data)} demo videos")
    logger.info(f"✓ Data saved to {filepath}")


if __name__ == "__main__":
    main()
