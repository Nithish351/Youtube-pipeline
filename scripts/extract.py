from googleapiclient.discovery import build
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import YOUTUBE_API_KEY

youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

request = youtube.search().list(
    part="snippet",
    q="technology",
    type="video",
    maxResults=50
)

response = request.execute()

videos = []

for item in response["items"]:
    videos.append({
        "video_id": item["id"]["videoId"],
        "title": item["snippet"]["title"],
        "channel": item["snippet"]["channelTitle"],
        "published_at": item["snippet"]["publishedAt"]
    })

os.makedirs("data/raw", exist_ok=True)
with open("data/raw/videos.json", "w") as f:
    json.dump(videos, f, indent=4)

print(f"✓ Extracted {len(videos)} YouTube videos")
print("✓ Saved to data/raw/videos.json")