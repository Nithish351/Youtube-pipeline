"""
Flask server to serve YouTube data as JSON API
"""

from flask import Flask, jsonify, send_from_directory
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

app = Flask(__name__, static_folder='dashboard', static_url_path='')

DATA_FILE = "data/processed/videos.csv"

def get_video_data():
    """Load video data from CSV"""
    try:
        df = pd.read_csv(DATA_FILE)
        return df
    except FileNotFoundError:
        return None

@app.route('/')
def dashboard():
    """Serve the dashboard"""
    return send_from_directory('dashboard', 'index.html')

@app.route('/api/videos')
def api_videos():
    """Get all videos as JSON"""
    df = get_video_data()
    if df is None:
        return jsonify({"error": "No data found"}), 404
    
    videos = df.to_dict('records')
    return jsonify(videos)

@app.route('/api/stats')
def api_stats():
    """Get dashboard statistics"""
    df = get_video_data()
    if df is None:
        return jsonify({"error": "No data found"}), 404
    
    stats = {
        "total_videos": len(df),
        "unique_channels": df['channel_title'].nunique(),
        "avg_title_length": round(df['title_length'].mean(), 1),
        "oldest_date": str(df['published_at'].min()),
        "newest_date": str(df['published_at'].max()),
        "last_updated": datetime.now().isoformat()
    }
    
    return jsonify(stats)

@app.route('/api/videos-by-month')
def api_videos_by_month():
    """Get videos grouped by month"""
    df = get_video_data()
    if df is None:
        return jsonify({"error": "No data found"}), 404
    
    df['published_at'] = pd.to_datetime(df['published_at'])
    monthly = df.groupby(df['published_at'].dt.to_period('M')).size()
    
    result = {
        "labels": [str(idx) for idx in monthly.index],
        "data": monthly.values.tolist()
    }
    
    return jsonify(result)

@app.route('/api/title-length-distribution')
def api_title_length():
    """Get title length distribution"""
    df = get_video_data()
    if df is None:
        return jsonify({"error": "No data found"}), 404
    
    # Create bins
    bins = [20, 30, 40, 50, 60, 70, 80, 100, 200]
    labels = ['20-30', '31-40', '41-50', '51-60', '61-70', '71-80', '81-100']
    
    distribution = pd.cut(df['title_length'], bins=bins, labels=labels).value_counts().sort_index()
    
    result = {
        "labels": distribution.index.astype(str).tolist(),
        "data": distribution.values.tolist()
    }
    
    return jsonify(result)

@app.route('/api/top-channels')
def api_top_channels():
    """Get top channels by video count"""
    df = get_video_data()
    if df is None:
        return jsonify({"error": "No data found"}), 404
    
    top_channels = df['channel_title'].value_counts().head(10)
    
    result = {
        "labels": top_channels.index.tolist(),
        "data": top_channels.values.tolist()
    }
    
    return jsonify(result)

@app.route('/api/latest-videos')
def api_latest_videos():
    """Get latest 10 videos"""
    df = get_video_data()
    if df is None:
        return jsonify({"error": "No data found"}), 404
    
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

if __name__ == '__main__':
    print("🚀 Starting YouTube Data Pipeline Dashboard Server")
    print("📊 Dashboard: http://localhost:5000")
    print("🔌 API Endpoints:")
    print("   - GET /api/videos (all videos)")
    print("   - GET /api/stats (statistics)")
    print("   - GET /api/videos-by-month (monthly trends)")
    print("   - GET /api/title-length-distribution (title distribution)")
    print("   - GET /api/top-channels (top channels)")
    print("   - GET /api/latest-videos (10 latest videos)")
    app.run(debug=True, port=5000, use_reloader=False)
