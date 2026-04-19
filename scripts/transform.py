import json
import pandas as pd
from pathlib import Path

# Find the latest raw data file (prefer videos.json, then youtube_videos_*.json)
raw_files = list(Path("data/raw").glob("videos.json"))
if not raw_files:
    raw_files = list(Path("data/raw").glob("youtube_videos_*.json"))

if not raw_files:
    print("Error: No raw data files found")
    exit(1)

latest_file = max(raw_files, key=lambda x: x.stat().st_mtime)
print(f"Loading data from: {latest_file}")

with open(latest_file) as f:
    data = json.load(f)

# Extract video info from search results
videos = []

# Handle both formats: search results and simple video list
for item in data:
    # If it's a search result with id.videoId structure
    if isinstance(item.get("id"), dict) and "videoId" in item.get("id", {}):
        video = {
            "video_id": item.get("id", {}).get("videoId"),
            "title": item.get("snippet", {}).get("title"),
            "channel_title": item.get("snippet", {}).get("channelTitle"),
            "description": item.get("snippet", {}).get("description"),
            "published_at": item.get("snippet", {}).get("publishedAt"),
            "thumbnail_url": item.get("snippet", {}).get("thumbnails", {}).get("high", {}).get("url"),
        }
    # If it's a simple video list (with direct video_id)
    else:
        video = {
            "video_id": item.get("video_id"),
            "title": item.get("title"),
            "channel_title": item.get("channel"),
            "description": item.get("description", ""),
            "published_at": item.get("published_at"),
            "thumbnail_url": "",
        }
    
    videos.append(video)

df = pd.DataFrame(videos)

# Clean and transform
df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce")
df["title_length"] = df["title"].apply(len)
df.drop_duplicates(subset=["video_id"], inplace=True)
df.dropna(subset=["video_id"], inplace=True)

# Save processed data
Path("data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("data/processed/videos.csv", index=False)

print(f"✓ Transformed {len(df)} videos")
print("✓ Data saved to data/processed/videos.csv")