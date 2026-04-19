"""
YouTube Channel Extraction Module
Extracts detailed channel information and statistics
"""

import sys
import os
import json
import re
from googleapiclient.discovery import build
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import YOUTUBE_API_KEY


def parse_channel_url(url):
    """
    Parse YouTube channel URL and extract channel ID
    
    Supports formats:
    - https://www.youtube.com/@channelname
    - https://www.youtube.com/c/channelid
    - https://www.youtube.com/channel/UCxxxxxxxxxxxx
    - https://youtube.com/user/username
    """
    try:
        # Handle different URL formats
        if not url.strip():
            return None, "Empty URL"
        
        # Remove whitespace
        url = url.strip()
        
        # Parse URL
        parsed = urlparse(url)
        
        # Extract channel ID based on path pattern
        path = parsed.path.strip('/')
        
        if path.startswith('channel/'):
            # Direct channel ID: /channel/UCxxxx
            channel_id = path.replace('channel/', '')
            return channel_id, None
        
        elif path.startswith('c/'):
            # Legacy custom URL: /c/channelname
            custom_name = path.replace('c/', '')
            # This is a custom URL, needs API lookup
            return custom_name, "custom_url"
        
        elif path.startswith('user/'):
            # User URL: /user/username
            username = path.replace('user/', '')
            # This is a username, needs API lookup
            return username, "username"
        
        elif path.startswith('@'):
            # Handle URL with @username at the beginning
            if '/@' in url:
                # Format: /youtube.com/@channelname
                custom_name = path.replace('@', '')
                return custom_name, "custom_url"
            else:
                # Just @channelname
                return path[1:], "custom_url"
        
        # Check for query parameter (sometimes c=... is used)
        if 'c' in parse_qs(parsed.query):
            custom_name = parse_qs(parsed.query)['c'][0]
            return custom_name, "custom_url"
        
        return None, "Invalid URL format"
    
    except Exception as e:
        return None, f"URL parsing error: {str(e)}"


def resolve_custom_url(youtube, identifier, lookup_type):
    """
    Resolve custom URL or username to channel ID using YouTube API
    """
    try:
        if lookup_type == "custom_url":
            # Look up by custom URL (forHandle)
            request = youtube.search().list(
                part="snippet",
                q=identifier,
                type="channel",
                maxResults=1
            )
            response = request.execute()
            
            if response.get("items"):
                return response["items"][0]["snippet"]["channelId"], None
        
        elif lookup_type == "username":
            # Look up by username (for /user/ URLs)
            request = youtube.channels().list(
                part="id",
                forUsername=identifier
            )
            response = request.execute()
            
            if response.get("items"):
                return response["items"][0]["id"], None
        
        return None, f"Could not resolve {lookup_type}: {identifier}"
    
    except Exception as e:
        return None, f"Error resolving {lookup_type}: {str(e)}"


def extract_channel_info(channel_id):
    """
    Extract comprehensive channel information from YouTube API
    
    Returns:
    - Channel metadata (name, description, subscribers, views, video count)
    - All videos from the channel
    """
    try:
        if not YOUTUBE_API_KEY:
            return None, "YouTube API key not configured"
        
        youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
        
        print(f"🔍 Fetching channel info for ID: {channel_id}")
        

        # Get channel statistics
        channel_request = youtube.channels().list(
            part="snippet,statistics,contentDetails",
            id=channel_id
        )
        channel_response = channel_request.execute()
        print("[DEBUG] channels.list response:", json.dumps(channel_response, indent=2, default=str))

        if not channel_response.get("items"):
            return None, "Channel not found"

        channel_data = channel_response["items"][0]

        channel_info = {
            "channel_id": channel_id,
            "title": channel_data["snippet"].get("title", ""),
            "description": channel_data["snippet"].get("description", ""),
            "thumbnail": channel_data["snippet"].get("thumbnails", {}).get("high", {}).get("url", ""),
            "subscriber_count": int(channel_data["statistics"].get("subscriberCount", 0) or 0),
            "view_count": int(channel_data["statistics"].get("viewCount", 0) or 0),
            "uploaded_playlist": channel_data["contentDetails"].get("relatedPlaylists", {}).get("uploads", ""),
            "video_count": int(channel_data["statistics"].get("videoCount", 0) or 0)
        }

        print(f"✓ Channel: {channel_info['title']}")
        print(f"  Videos (API): {channel_info['video_count']}")
        print(f"  Subscribers: {channel_info['subscriber_count']}")
        print(f"  Total Views: {channel_info['view_count']}")

        # Get all videos from uploads playlist (with full pagination)
        print(f"🔍 Fetching videos from uploads playlist: {channel_info['uploaded_playlist']}")
        videos = []
        next_page_token = None
        playlist_id = channel_info["uploaded_playlist"]
        playlist_attempted = False
        playlist_failed = False

        if playlist_id:
            try:
                playlist_attempted = True
                while True:
                    playlist_request = youtube.playlistItems().list(
                        part="snippet",
                        playlistId=playlist_id,
                        maxResults=50,
                        pageToken=next_page_token
                    )
                    playlist_response = playlist_request.execute()
                    print("[DEBUG] playlistItems.list response:", json.dumps(playlist_response, indent=2, default=str))
                    for item in playlist_response.get("items", []):
                        snippet = item.get("snippet", {})
                        video_id = snippet.get("resourceId", {}).get("videoId") or snippet.get("videoId")
                        video = {
                            "video_id": video_id,
                            "title": snippet.get("title"),
                            "description": snippet.get("description"),
                            "published_at": snippet.get("publishedAt"),
                            "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                            "channel_id": channel_data["id"],
                            "channel_title": channel_data["snippet"].get("title")
                        }
                        videos.append(video)
                    next_page_token = playlist_response.get("nextPageToken")
                    if not next_page_token:
                        break
            except Exception as e:
                print(f"[ERROR] Playlist extraction failed: {e}")
                playlist_failed = True

        # Fallback: If playlist extraction failed or returned no videos, use search API
        if not videos:
            print("[DEBUG] Falling back to search API for videos...")
            try:
                next_page_token = None
                while True:
                    search_request = youtube.search().list(
                        part="snippet",
                        channelId=channel_id,
                        maxResults=50,
                        order="date",
                        type="video",
                        pageToken=next_page_token
                    )
                    search_response = search_request.execute()
                    print("[DEBUG] search.list response:", json.dumps(search_response, indent=2, default=str))
                    for item in search_response.get("items", []):
                        snippet = item.get("snippet", {})
                        video_id = item.get("id", {}).get("videoId")
                        video = {
                            "video_id": video_id,
                            "title": snippet.get("title"),
                            "description": snippet.get("description"),
                            "published_at": snippet.get("publishedAt"),
                            "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                            "channel_id": channel_id,
                            "channel_title": channel_info["title"]
                        }
                        videos.append(video)
                    next_page_token = search_response.get("nextPageToken")
                    if not next_page_token:
                        break
            except Exception as e:
                print(f"[ERROR] Search API fallback failed: {e}")

        print(f"✓ Extracted {len(videos)} videos (API videoCount: {channel_info['video_count']})")

        # Return both API videoCount and fetched video count
        channel_info["fetched_video_count"] = len(videos)
        channel_info["video_count_discrepancy"] = channel_info["video_count"] - len(videos)

        return {
            "channel_info": channel_info,
            "videos": videos
        }, None
    
    except Exception as e:
        error_msg = f"Error extracting channel data: {str(e)}"
        print(f"✗ {error_msg}")
        return None, error_msg


def extract_channel_from_url(channel_url):
    """
    Main function: Extract channel data from a YouTube URL
    
    Returns:
    - Channel info and videos dict, or
    - None with error message
    """
    try:
        # Parse URL to get channel ID or identifier
        identifier, url_type = parse_channel_url(channel_url)
        
        if not identifier:
            return None, url_type  # url_type contains the error message
        
        if not YOUTUBE_API_KEY:
            return None, "YouTube API key not configured"
        
        youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
        
        # Resolve custom URL if needed
        if url_type in ("custom_url", "username"):
            channel_id, error = resolve_custom_url(youtube, identifier, url_type)
            if error:
                return None, error
        else:
            channel_id = identifier
        
        # Extract full channel info
        return extract_channel_info(channel_id)
    
    except Exception as e:
        return None, f"Error processing channel URL: {str(e)}"


if __name__ == "__main__":
    # Test the module
    if len(sys.argv) > 1:
        url = sys.argv[1]
        data, error = extract_channel_from_url(url)
        if error:
            print(f"Error: {error}")
        else:
            print(json.dumps(data, indent=2, default=str))
