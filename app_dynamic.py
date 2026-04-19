"""
Enhanced Flask server with dynamic YouTube extraction by topic and channel analysis
"""

from flask import Flask, jsonify, send_from_directory, request
import pandas as pd
import json
import os
import threading
from pathlib import Path
from datetime import datetime
from googleapiclient.discovery import build
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config.config import YOUTUBE_API_KEY
from scripts.extract_channel import extract_channel_from_url, parse_channel_url
from scripts.transform_channel import (
    transform_channel_data, 
    calculate_channel_metrics,
    get_videos_by_month,
    get_title_length_distribution,
    get_upload_frequency,
    load_channel_data,
    load_channel_info
)

# Function to extract playlist videos and stats
def extract_playlist_videos(playlist_url):
    try:
        if not YOUTUBE_API_KEY:
            return None, "YouTube API key not configured"
        import re
        match = re.search(r"[?&]list=([a-zA-Z0-9_-]+)", playlist_url)
        if not match:
            return None, "Invalid playlist URL: could not find 'list' parameter"
        playlist_id = match.group(1)
        youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
        videos = []
        next_page_token = None
        while True:
            playlist_request = youtube.playlistItems().list(
                part="snippet,contentDetails",
                playlistId=playlist_id,
                maxResults=50,
                pageToken=next_page_token
            )
            playlist_response = playlist_request.execute()
            for item in playlist_response.get("items", []):
                video_id = item["contentDetails"].get("videoId")
                snippet = item.get("snippet", {})
                video = {
                    "video_id": video_id,
                    "title": snippet.get("title"),
                    "description": snippet.get("description", ""),
                    "published_at": snippet.get("publishedAt"),
                    "thumbnail_url": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                }
                videos.append(video)
            next_page_token = playlist_response.get("nextPageToken")
            if not next_page_token:
                break
        # Fetch view and like counts for all videos (in batches of 50)
        view_counts = []
        like_counts = []
        for i in range(0, len(videos), 50):
            batch_ids = [v["video_id"] for v in videos[i:i+50] if v["video_id"]]
            if not batch_ids:
                continue
            videos_request = youtube.videos().list(
                part="statistics",
                id=",".join(batch_ids)
            )
            videos_response = videos_request.execute()
            stats_map = {item["id"]: item["statistics"] for item in videos_response.get("items", [])}
            for v in videos[i:i+50]:
                stats = stats_map.get(v["video_id"], {})
                v["view_count"] = int(stats.get("viewCount", 0))
                v["like_count"] = int(stats.get("likeCount", 0)) if "likeCount" in stats else 0
                view_counts.append(v["view_count"])
                like_counts.append(v["like_count"])
        total_views = sum(view_counts)
        avg_views = total_views / len(videos) if videos else 0
        total_likes = sum(like_counts)
        avg_likes = total_likes / len(videos) if videos else 0
        avg_title_length = sum(len(v["title"]) for v in videos if v["title"]) / len(videos) if videos else 0
        videos_sorted = sorted([v for v in videos if v["published_at"]], key=lambda x: x["published_at"], reverse=True)
        latest_10 = [{
            "title": v["title"],
            "published_at": v["published_at"],
            "view_count": v.get("view_count", 0),
            "like_count": v.get("like_count", 0)
        } for v in videos_sorted[:10]]
        stats = {
            "total_videos": len(videos),
            "total_views": total_views,
            "avg_views_per_video": round(avg_views, 2),
            "total_likes": total_likes,
            "avg_likes_per_video": round(avg_likes, 2),
            "avg_title_length": round(avg_title_length, 2),
            "latest_10_videos": latest_10
        }
        return {"videos": videos, "stats": stats}, None
    except Exception as e:
        return None, f"Error extracting playlist: {str(e)}"
app = Flask(__name__, static_folder='dashboard', static_url_path='/static')

# Log each incoming request method and path for debugging
@app.before_request
def _log_request():
    try:
        print(f"--> Incoming request: {request.method} {request.path}")
    except Exception:
        pass

# Topic mapping
TOPICS = {
    "ai": {"name": "AI & Automation Tools", "keywords": "AI automation tools machine learning"},
    "gaming": {"name": "Immersive Gaming (Roblox/Minecraft)", "keywords": "roblox minecraft gaming"},
    "tech-reviews": {"name": "High-Spec Tech Reviews", "keywords": "tech reviews gadgets unboxing"},
    "ai-explainers": {"name": "Generative AI Explainers", "keywords": "generative AI chatGPT tutorial"},
    "storytelling": {"name": "Dramatized Storytelling", "keywords": "storytelling revenge betrayal drama"},
    "finance": {"name": "Personal Finance & Investing", "keywords": "personal finance investing stocks"},
    "smart-home": {"name": "Smart Home & IoT Integration", "keywords": "smart home IoT automation"},
    "digital-nomad": {"name": "Digital Nomad & Remote Work", "keywords": "digital nomad remote work lifestyle"},
    "cybersecurity": {"name": "Cybersecurity & Data Privacy", "keywords": "cybersecurity hacking privacy"},
    "vlog": {"name": "Authentic Day in the Life Vlogs", "keywords": "day in the life vlog routine"}
}

DATA_FILE = "data/processed/videos.csv"
RAW_DATA_FILE = "data/raw/videos.json"
CURRENT_TOPIC = "ai"  # Default topic



@app.route('/')
def dashboard():
    """Serve the enhanced dashboard with both topic and channel analysis"""
    return send_from_directory('dashboard', 'index_channel.html')

@app.route('/api/topics')
def api_topics():
    """Get available topics"""
    topics_list = [{"key": key, "name": value["name"]} for key, value in TOPICS.items()]
    return jsonify(topics_list)

@app.route('/api/extract-playlist', methods=['GET', 'POST'])
def api_extract_playlist():
    """Extract playlist data from YouTube playlist URL (GET or POST)"""
    try:
        if request.method == 'POST':
            data = request.get_json()
            playlist_url = data.get('playlist_url', '').strip() if data else ''
        else:
            playlist_url = request.args.get('playlist_url', '').strip()
        if not playlist_url:
            return jsonify({"error": "Playlist URL is required"}), 400
        print(f"\n🔗 Processing playlist URL: {playlist_url}")
        playlist_data, error = extract_playlist_videos(playlist_url)
        if error:
            print(f"✗ Playlist extraction error: {error}")
            return jsonify({"error": error}), 400
        stats = playlist_data["stats"]
        return jsonify({
            "status": "success",
            "total_videos": stats["total_videos"],
            "total_views": stats["total_views"],
            "avg_views_per_video": stats["avg_views_per_video"],
            "total_likes": stats["total_likes"],
            "avg_likes_per_video": stats["avg_likes_per_video"],
            "avg_title_length": stats["avg_title_length"],
            "latest_10_videos": stats["latest_10_videos"]
        })
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/videos')
def api_videos():
    """Get all videos as JSON"""
    try:
        df = pd.read_csv(DATA_FILE)
        videos = df.to_dict('records')
        return jsonify(videos)
    except FileNotFoundError:
        return jsonify({"error": "No data found"}), 404

@app.route('/api/stats')
def api_stats():
    """Get dashboard statistics"""
    try:
        df = pd.read_csv(DATA_FILE)
        
        stats = {
            "total_videos": len(df),
            "unique_channels": df['channel_title'].nunique(),
            "avg_title_length": round(df['title_length'].mean(), 1),
            "oldest_date": str(df['published_at'].min()),
            "newest_date": str(df['published_at'].max()),
            "last_updated": datetime.now().isoformat()
        }
        
        return jsonify(stats)
    except FileNotFoundError:
        return jsonify({
            "total_videos": 0,
            "unique_channels": 0,
            "avg_title_length": 0,
            "oldest_date": "N/A",
            "newest_date": "N/A",
            "last_updated": datetime.now().isoformat(),
            "message": "Select a topic to extract data"
        })

@app.route('/api/videos-by-month')
def api_videos_by_month():
    """Get videos grouped by month"""
    try:
        df = pd.read_csv(DATA_FILE)
        df['published_at'] = pd.to_datetime(df['published_at'])
        monthly = df.groupby(df['published_at'].dt.to_period('M')).size()
        
        result = {
            "labels": [str(idx) for idx in monthly.index],
            "data": monthly.values.tolist()
        }
        return jsonify(result)
    except FileNotFoundError:
        return jsonify({"labels": [], "data": []})

@app.route('/api/title-length-distribution')
def api_title_length():
    """Get title length distribution"""
    try:
        df = pd.read_csv(DATA_FILE)
        bins = [0, 30, 40, 50, 60, 70, 80, 100, 300]
        labels = ['<30', '31-40', '41-50', '51-60', '61-70', '71-80', '81-100', '100+']
        
        distribution = pd.cut(df['title_length'], bins=bins, labels=labels).value_counts().sort_index()
        
        result = {
            "labels": distribution.index.astype(str).tolist(),
            "data": distribution.values.tolist()
        }
        return jsonify(result)
    except FileNotFoundError:
        return jsonify({"labels": [], "data": []})

@app.route('/api/top-channels')
def api_top_channels():
    """Get top channels by video count"""
    try:
        df = pd.read_csv(DATA_FILE)
        top_channels = df['channel_title'].value_counts().head(10)
        
        result = {
            "labels": top_channels.index.tolist(),
            "data": top_channels.values.tolist()
        }
        return jsonify(result)
    except FileNotFoundError:
        return jsonify({"labels": [], "data": []})

@app.route('/api/latest-videos')
def api_latest_videos():
    """Get latest 10 videos"""
    try:
        df = pd.read_csv(DATA_FILE)
        df['published_at'] = pd.to_datetime(df['published_at'])
        latest = df.nlargest(10, 'published_at')[['title', 'channel_title', 'published_at', 'title_length']]
        
        videos = []
        for _, row in latest.iterrows():
            videos.append({
                "title": row['title'][:60] + "..." if len(row['title']) > 60 else row['title'],
                "channel": row['channel_title'],
                "date": row['published_at'].strftime('%Y-%m-%d'),
                "length": int(row['title_length'])
            })
        
        return jsonify(videos)
    except FileNotFoundError:
        return jsonify([])


# ============ TOPIC-BASED EXTRACTION ============
@app.route('/api/extract', methods=['POST'])
def api_extract():
    """Extract videos for a given topic key (POST { topic: 'ai' })"""
    try:
        data = request.get_json() or {}
        topic_key = data.get('topic', '').strip()
        if not topic_key:
            return jsonify({"error": "Topic key is required"}), 400
        if topic_key not in TOPICS:
            return jsonify({"error": f"Unknown topic '{topic_key}'"}), 400

        keywords = TOPICS[topic_key].get('keywords', topic_key)
        print(f"\n🔎 Extracting topic '{topic_key}' using keywords: {keywords}")

        # Perform YouTube search for the topic keywords
        youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
        req = youtube.search().list(
            part='snippet',
            q=keywords,
            type='video',
            maxResults=50
        )
        resp = req.execute()
        items = resp.get('items', [])

        # Normalize and save raw results
        raw_videos = []
        for it in items:
            raw_videos.append({
                'id': it.get('id'),
                'snippet': it.get('snippet')
            })

        os.makedirs('data/raw', exist_ok=True)
        with open(RAW_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(raw_videos, f, indent=2, ensure_ascii=False)

        # Transform raw -> processed (same logic as scripts/transform.py)
        try:
            videos = []
            for item in raw_videos:
                # search result format
                id_obj = item.get('id', {}) or {}
                snippet = item.get('snippet', {}) or {}
                video_id = id_obj.get('videoId') if isinstance(id_obj, dict) else None
                videos.append({
                    'video_id': video_id,
                    'title': snippet.get('title'),
                    'channel_title': snippet.get('channelTitle'),
                    'description': snippet.get('description'),
                    'published_at': snippet.get('publishedAt'),
                    'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url') if snippet.get('thumbnails') else ''
                })

            df = pd.DataFrame(videos)
            df['published_at'] = pd.to_datetime(df['published_at'], errors='coerce')
            df['title_length'] = df['title'].fillna('').apply(len)
            df.drop_duplicates(subset=['video_id'], inplace=True)
            df.dropna(subset=['video_id'], inplace=True)
            os.makedirs('data/processed', exist_ok=True)
            df.to_csv(DATA_FILE, index=False)
        except Exception as te:
            print(f"✗ Transformation error: {te}")
            return jsonify({"error": f"Transformation failed: {te}"}), 500

        message = f"Extracted {len(df)} videos for topic '{topic_key}'"
        print(f"✓ {message}")
        return jsonify({"status": "success", "topic": topic_key, "message": message})

    except Exception as e:
        print(f"✗ Error in /api/extract: {e}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

# ============ CHANNEL ANALYSIS ENDPOINTS ============

@app.route('/api/extract-channel', methods=['POST'])
def api_extract_channel():
    """Extract channel data from YouTube URL"""
    try:
        data = request.json
        channel_url = data.get('channel_url', '').strip()
        
        if not channel_url:
            return jsonify({"error": "Channel URL is required"}), 400
        
        print(f"\n🔗 Processing channel URL: {channel_url}")
        
        # Extract channel data
        channel_data, error = extract_channel_from_url(channel_url)
        if error:
            print(f"✗ Extraction error: {error}")
            return jsonify({"error": error}), 400
        
        # Transform channel data
        channel_info, df, error = transform_channel_data(channel_data)
        if error:
            print(f"✗ Transformation error: {error}")
            return jsonify({"error": error}), 500
        
        # Calculate metrics
        metrics = calculate_channel_metrics(channel_info, df)
        
        print(f"✓ Channel analysis complete: {metrics['channel_name']}")
        
        return jsonify({
            "status": "success",
            "channel_name": metrics['channel_name'],
            "total_videos": metrics['total_videos'],
            "subscriber_count": metrics['subscriber_count'],
            "total_views": metrics['total_views'],
            "message": f"Successfully analyzed channel '{metrics['channel_name']}' with {metrics['total_videos']} videos"
        })
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route('/api/channel/info')
def api_channel_info():
    """Get current channel information"""
    try:
        channel_info, error = load_channel_info()
        if error:
            return jsonify({"error": "No channel data loaded"}), 404
        
        return jsonify(channel_info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/channel/stats')
def api_channel_stats():
    """Get channel statistics"""
    try:
        channel_info, info_error = load_channel_info()
        df, data_error = load_channel_data()
        
        if info_error or data_error:
            return jsonify({
                "channel_name": "No channel loaded",
                "subscriber_count": 0,
                "total_views": 0,
                "total_videos": 0,
                "avg_views_per_video": 0,
                "avg_title_length": 0,
                "channel_age_days": 0
            })
        
        metrics = calculate_channel_metrics(channel_info, df)
        
        # Calculate channel age
        if metrics['oldest_video'] and metrics['newest_video']:
            channel_age = (metrics['newest_video'] - metrics['oldest_video']).days
        else:
            channel_age = 0
        
        return jsonify({
            "channel_name": metrics['channel_name'],
            "subscriber_count": metrics['subscriber_count'],
            "total_views": metrics['total_views'],
            "total_videos": metrics['total_videos'],
            "avg_views_per_video": metrics['avg_views_per_video'],
            "avg_title_length": round(metrics['avg_title_length'], 1),
            "channel_age_days": channel_age,
            "oldest_video": str(metrics['oldest_video']) if metrics['oldest_video'] else "N/A",
            "newest_video": str(metrics['newest_video']) if metrics['newest_video'] else "N/A"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/channel/videos')
def api_channel_videos():
    """Get all channel videos"""
    try:
        df, error = load_channel_data()
        if error:
            return jsonify([])
        
        videos = []
        for _, row in df.iterrows():
            videos.append({
                "video_id": row['video_id'],
                "title": row['title'],
                "published_at": str(row['published_at']),
                "title_length": int(row['title_length'])
            })
        
        return jsonify(videos)
    except Exception as e:
        return jsonify([])

@app.route('/api/channel/videos-by-month')
def api_channel_videos_by_month():
    """Get channel videos grouped by month"""
    try:
        df, error = load_channel_data()
        if error:
            return jsonify({"labels": [], "data": []})
        
        result = get_videos_by_month(df)
        return jsonify(result)
    except Exception as e:
        return jsonify({"labels": [], "data": []})

@app.route('/api/channel/title-length-distribution')
def api_channel_title_length():
    """Get channel title length distribution"""
    try:
        df, error = load_channel_data()
        if error:
            return jsonify({"labels": [], "data": []})
        
        result = get_title_length_distribution(df)
        return jsonify(result)
    except Exception as e:
        return jsonify({"labels": [], "data": []})

@app.route('/api/channel/upload-frequency')
def api_channel_upload_frequency():
    """Get channel upload frequency"""
    try:
        df, error = load_channel_data()
        if error:
            return jsonify({"labels": [], "data": []})
        
        result = get_upload_frequency(df)
        return jsonify(result)
    except Exception as e:
        return jsonify({"labels": [], "data": []})

@app.route('/api/channel/latest-videos')
def api_channel_latest_videos():
    """Get latest 10 videos from channel"""
    try:
        df, error = load_channel_data()
        if error:
            return jsonify([])
        
        latest = df.nlargest(10, 'published_at')
        
        videos = []
        for _, row in latest.iterrows():
            videos.append({
                "title": row['title'][:60] + "..." if len(row['title']) > 60 else row['title'],
                "published_at": row['published_at'].strftime('%Y-%m-%d'),
                "title_length": int(row['title_length'])
            })
        
        return jsonify(videos)
    except Exception as e:
        return jsonify([])


if __name__ == '__main__':
    print("🚀 Starting YouTube Data Pipeline - Dynamic Topic & Channel Analysis")
    print("📊 Dashboard: http://localhost:5000")
    print("\n🔌 TOPIC EXTRACTION ENDPOINTS:")
    print("   - POST /api/extract (topic-based extraction)")
    print("   - GET /api/topics (available topics)")
    print("   - GET /api/stats (topic statistics)")
    print("   - GET /api/videos (all topic videos)")
    print("   - GET /api/videos-by-month")
    print("   - GET /api/title-length-distribution")
    print("   - GET /api/top-channels")
    print("   - GET /api/latest-videos")
    print("\n📺 CHANNEL ANALYSIS ENDPOINTS:")
    print("   - POST /api/extract-channel (submit channel URL)")
    print("   - GET /api/channel/info (channel information)")
    print("   - GET /api/channel/stats (channel statistics)")
    print("   - GET /api/channel/videos (all channel videos)")
    print("   - GET /api/channel/videos-by-month")
    print("   - GET /api/channel/title-length-distribution")
    print("   - GET /api/channel/upload-frequency")
    print("   - GET /api/channel/latest-videos")
    print("\n" + "="*60)
    app.run(debug=True, port=5000, use_reloader=False)
