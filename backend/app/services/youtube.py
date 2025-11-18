"""
YouTube Data API service.
"""
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from typing import List, Dict, Optional
from datetime import datetime
import json

from app.core.config import settings


class YouTubeService:
    """Service for interacting with YouTube Data API."""

    def __init__(self):
        self.api_key = settings.YOUTUBE_API_KEY

    def get_public_client(self):
        """Get a YouTube client for public data (using API key)."""
        return build('youtube', 'v3', developerKey=self.api_key)

    def get_authenticated_client(self, access_token: str):
        """Get a YouTube client for authenticated operations."""
        credentials = Credentials(token=access_token)
        return build('youtube', 'v3', credentials=credentials)

    def get_oauth_flow(self) -> Flow:
        """Get OAuth flow for YouTube authentication."""
        client_config = {
            "web": {
                "client_id": settings.YOUTUBE_CLIENT_ID,
                "client_secret": settings.YOUTUBE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.YOUTUBE_REDIRECT_URI]
            }
        }

        flow = Flow.from_client_config(
            client_config,
            scopes=[
                'https://www.googleapis.com/auth/youtube.force-ssl',
                'https://www.googleapis.com/auth/youtube.readonly'
            ],
            redirect_uri=settings.YOUTUBE_REDIRECT_URI
        )
        return flow

    async def get_video_details(self, video_id: str) -> Optional[Dict]:
        """Get video details from YouTube."""
        try:
            youtube = self.get_public_client()
            request = youtube.videos().list(
                part="snippet,statistics",
                id=video_id
            )
            response = request.execute()

            if not response.get('items'):
                return None

            item = response['items'][0]
            snippet = item['snippet']
            stats = item.get('statistics', {})

            return {
                "youtube_video_id": video_id,
                "title": snippet['title'],
                "description": snippet.get('description', ''),
                "thumbnail_url": snippet['thumbnails'].get('high', {}).get('url', ''),
                "channel_id": snippet['channelId'],
                "view_count": int(stats.get('viewCount', 0)),
                "like_count": int(stats.get('likeCount', 0)),
                "comment_count": int(stats.get('commentCount', 0))
            }
        except Exception as e:
            raise Exception(f"Failed to get video details: {str(e)}")

    async def get_video_comments(
        self,
        video_id: str,
        max_results: int = 100,
        page_token: Optional[str] = None
    ) -> Dict:
        """Get comments for a video."""
        try:
            youtube = self.get_public_client()
            request = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=min(max_results, 100),
                pageToken=page_token,
                order="time"
            )
            response = request.execute()

            comments = []
            for item in response.get('items', []):
                snippet = item['snippet']['topLevelComment']['snippet']
                comments.append({
                    "youtube_comment_id": item['id'],
                    "text": snippet['textDisplay'],
                    "author_name": snippet['authorDisplayName'],
                    "author_channel_id": snippet.get('authorChannelId', {}).get('value'),
                    "author_profile_image": snippet.get('authorProfileImageUrl'),
                    "like_count": snippet.get('likeCount', 0),
                    "reply_count": item['snippet'].get('totalReplyCount', 0),
                    "published_at": snippet['publishedAt']
                })

            return {
                "comments": comments,
                "next_page_token": response.get('nextPageToken')
            }
        except Exception as e:
            raise Exception(f"Failed to get comments: {str(e)}")

    async def post_comment_reply(
        self,
        access_token: str,
        parent_comment_id: str,
        reply_text: str
    ) -> Dict:
        """Post a reply to a comment."""
        try:
            youtube = self.get_authenticated_client(access_token)
            request = youtube.comments().insert(
                part="snippet",
                body={
                    "snippet": {
                        "parentId": parent_comment_id,
                        "textOriginal": reply_text
                    }
                }
            )
            response = request.execute()

            return {
                "comment_id": response['id'],
                "text": response['snippet']['textDisplay'],
                "published_at": response['snippet']['publishedAt']
            }
        except Exception as e:
            raise Exception(f"Failed to post reply: {str(e)}")

    async def set_moderation_status(
        self,
        access_token: str,
        comment_id: str,
        moderation_status: str  # 'published', 'heldForReview', 'rejected'
    ) -> bool:
        """Set moderation status for a comment."""
        try:
            youtube = self.get_authenticated_client(access_token)
            request = youtube.comments().setModerationStatus(
                id=comment_id,
                moderationStatus=moderation_status
            )
            request.execute()
            return True
        except Exception as e:
            raise Exception(f"Failed to set moderation status: {str(e)}")

    async def get_channel_videos(
        self,
        channel_id: str,
        max_results: int = 50
    ) -> List[Dict]:
        """Get videos from a channel."""
        try:
            youtube = self.get_public_client()

            # First get upload playlist ID
            channel_request = youtube.channels().list(
                part="contentDetails",
                id=channel_id
            )
            channel_response = channel_request.execute()

            if not channel_response.get('items'):
                return []

            uploads_playlist_id = channel_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']

            # Get videos from uploads playlist
            videos_request = youtube.playlistItems().list(
                part="snippet",
                playlistId=uploads_playlist_id,
                maxResults=max_results
            )
            videos_response = videos_request.execute()

            videos = []
            for item in videos_response.get('items', []):
                snippet = item['snippet']
                videos.append({
                    "youtube_video_id": snippet['resourceId']['videoId'],
                    "title": snippet['title'],
                    "thumbnail_url": snippet['thumbnails'].get('high', {}).get('url', ''),
                    "published_at": snippet['publishedAt']
                })

            return videos
        except Exception as e:
            raise Exception(f"Failed to get channel videos: {str(e)}")

    async def get_author_channel_info(self, channel_id: str) -> Optional[Dict]:
        """Get information about a comment author's channel."""
        try:
            youtube = self.get_public_client()
            request = youtube.channels().list(
                part="snippet,statistics,status",
                id=channel_id
            )
            response = request.execute()

            if not response.get('items'):
                return None

            item = response['items'][0]
            stats = item.get('statistics', {})

            return {
                "channel_id": channel_id,
                "title": item['snippet']['title'],
                "subscriber_count": int(stats.get('subscriberCount', 0)),
                "is_verified": item.get('status', {}).get('isLinked', False)
            }
        except Exception:
            return None


# Singleton instance
youtube_service = YouTubeService()
