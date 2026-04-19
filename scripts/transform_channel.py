"""
Channel Data Transformation Module
Transforms raw channel data into structured formats
"""

import pandas as pd
import os
import json
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def transform_channel_data(channel_data):
    """
    Transform raw channel data into structured CSV format
    
    Args:
        channel_data: Dict with 'channel_info' and 'videos' keys
    
    Returns:
        - Tuple of (channel_info_dict, videos_dataframe, error_message)
    """
    try:
        print("🔄 Transforming channel data...")
        
        channel_info = channel_data.get("channel_info", {})
        videos = channel_data.get("videos", [])
        
        # Process video data
        video_list = []
        
        for video in videos:
            processed_video = {
                "video_id": video.get("video_id"),
                "title": video.get("title"),
                "description": video.get("description", ""),
                "published_at": video.get("published_at"),
                "thumbnail_url": video.get("thumbnail", ""),
                "channel_id": video.get("channel_id"),
                "channel_title": video.get("channel_title"),
            }
            video_list.append(processed_video)
        
        # Create DataFrame
        df = pd.DataFrame(video_list)
        
        # Data cleaning
        if len(df) > 0:
            df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce")
            df["title_length"] = df["title"].apply(lambda x: len(str(x)) if pd.notna(x) else 0)
            
            # Remove duplicates
            df.drop_duplicates(subset=["video_id"], inplace=True)
            
            # Remove rows with missing video_id
            df.dropna(subset=["video_id"], inplace=True)
            
            # Sort by date
            df = df.sort_values("published_at", ascending=False)
            
            # Reset index
            df.reset_index(drop=True, inplace=True)
        
        print(f"✓ Transformed {len(df)} videos")
        
        # Save processed data
        os.makedirs("data/processed", exist_ok=True)
        csv_file = "data/processed/channel_videos.csv"
        df.to_csv(csv_file, index=False)
        print(f"✓ Saved to {csv_file}")
        
        # Save channel info as JSON
        channel_info["last_updated"] = datetime.now().isoformat()
        json_file = "data/processed/channel_info.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(channel_info, f, indent=2, default=str)
        print(f"✓ Saved channel info to {json_file}")
        
        return channel_info, df, None
    
    except Exception as e:
        error_msg = f"Error transforming channel data: {str(e)}"
        print(f"✗ {error_msg}")
        return None, None, error_msg


def calculate_channel_metrics(channel_info, df):
    """
    Calculate aggregated metrics for channel
    
    Returns:
        Dict with calculated metrics
    """
    try:
        metrics = {
            "channel_name": channel_info.get("title", ""),
            "channel_id": channel_info.get("channel_id", ""),
            "subscriber_count": channel_info.get("subscriber_count", 0),
            "total_views": channel_info.get("view_count", 0),
            "total_videos": len(df),
            "total_likes": 0,  # Will be enhanced with video stats API
            "avg_views_per_video": channel_info.get("view_count", 0) // len(df) if len(df) > 0 else 0,
            "oldest_video": df["published_at"].min() if len(df) > 0 else None,
            "newest_video": df["published_at"].max() if len(df) > 0 else None,
            "avg_title_length": df["title_length"].mean() if len(df) > 0 else 0,
            "description": channel_info.get("description", ""),
            "thumbnail": channel_info.get("thumbnail", ""),
        }
        
        return metrics
    
    except Exception as e:
        print(f"Error calculating metrics: {str(e)}")
        return None


def get_videos_by_month(df):
    """Get video count by month"""
    try:
        if len(df) == 0:
            return {"labels": [], "data": []}
        
        # Extract month from published_at
        df_copy = df.copy()
        df_copy["year_month"] = df_copy["published_at"].dt.to_period("M")
        
        # Count by month
        monthly_counts = df_copy.groupby("year_month").size()
        
        labels = [str(period) for period in monthly_counts.index]
        data = monthly_counts.values.tolist()
        
        return {"labels": labels, "data": data}
    
    except Exception as e:
        print(f"Error calculating videos by month: {str(e)}")
        return {"labels": [], "data": []}


def get_title_length_distribution(df):
    """Get distribution of title lengths"""
    try:
        if len(df) == 0:
            return {"labels": [], "data": []}
        
        # Create bins for title lengths
        bins = [0, 30, 40, 50, 60, 70, 80, 100, 500]
        labels = ["<30", "31-40", "41-50", "51-60", "61-70", "71-80", "81-100", "100+"]
        
        df_copy = df.copy()
        df_copy["length_bin"] = pd.cut(df_copy["title_length"], bins=bins, labels=labels)
        
        distribution = df_copy["length_bin"].value_counts().sort_index()
        
        return {
            "labels": distribution.index.tolist(),
            "data": distribution.values.tolist()
        }
    
    except Exception as e:
        print(f"Error calculating title length distribution: {str(e)}")
        return {"labels": [], "data": []}


def get_upload_frequency(df):
    """Get upload frequency over time"""
    try:
        if len(df) == 0:
            return {"labels": [], "data": []}
        
        # Count videos by day (or week if sparse)
        df_copy = df.copy()
        df_copy["day"] = df_copy["published_at"].dt.date
        
        daily_counts = df_copy.groupby("day").size()
        
        # Convert to weekly if more than 50 unique days
        if len(daily_counts) > 50:
            df_copy["week"] = df_copy["published_at"].dt.to_period("W")
            weekly_counts = df_copy.groupby("week").size()
            labels = [str(week) for week in weekly_counts.index]
            data = weekly_counts.values.tolist()
        else:
            labels = [str(day) for day in daily_counts.index]
            data = daily_counts.values.tolist()
        
        # Limit to last 30 periods for readability
        if len(labels) > 30:
            labels = labels[-30:]
            data = data[-30:]
        
        return {"labels": labels, "data": data}
    
    except Exception as e:
        print(f"Error calculating upload frequency: {str(e)}")
        return {"labels": [], "data": []}


def load_channel_data(csv_file="data/processed/channel_videos.csv"):
    """
    Load previously processed channel data from CSV
    
    Returns:
        DataFrame with video data
    """
    try:
        if not os.path.exists(csv_file):
            return None, f"File not found: {csv_file}"
        
        df = pd.read_csv(csv_file)
        df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce")
        
        return df, None
    
    except Exception as e:
        return None, f"Error loading channel data: {str(e)}"


def load_channel_info(json_file="data/processed/channel_info.json"):
    """
    Load previously processed channel info from JSON
    
    Returns:
        Dict with channel info
    """
    try:
        if not os.path.exists(json_file):
            return None, f"File not found: {json_file}"
        
        with open(json_file, 'r', encoding='utf-8') as f:
            channel_info = json.load(f)
        
        return channel_info, None
    
    except Exception as e:
        return None, f"Error loading channel info: {str(e)}"


if __name__ == "__main__":
    # Test the module
    from scripts.extract_channel import extract_channel_from_url
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
        data, error = extract_channel_from_url(url)
        
        if error:
            print(f"Extraction error: {error}")
        else:
            channel_info, df, error = transform_channel_data(data)
            if error:
                print(f"Transformation error: {error}")
            else:
                metrics = calculate_channel_metrics(channel_info, df)
                print(f"\nChannel Metrics:")
                print(f"  Channel: {metrics['channel_name']}")
                print(f"  Videos: {metrics['total_videos']}")
                print(f"  Subscribers: {metrics['subscriber_count']}")
                print(f"  Total Views: {metrics['total_views']}")
