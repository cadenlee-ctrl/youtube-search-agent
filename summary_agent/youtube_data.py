"""
YouTube 데이터 추출기 (메타데이터 & 댓글)
"""

from googleapiclient.discovery import build
from typing import Dict, List, Optional
import os


class YouTubeDataExtractor:
    """YouTube Data API를 사용한 메타데이터 및 댓글 추출"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: YouTube Data API v3 키 (없으면 환경변수 사용)
        """
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY') or os.getenv('YOUTUBE_API_KEY')
        if self.api_key:
            self.youtube = build('youtube', 'v3', developerKey=self.api_key)
        else:
            self.youtube = None
    
    def get_video_metadata(self, video_id: str) -> Dict:
        """영상 메타데이터 가져오기"""
        if not self.youtube:
            return {
                'video_id': video_id,
                'title': 'Unknown',
                'channel_title': 'Unknown',
                'view_count': 0,
                'like_count': 0,
                'comment_count': 0,
                'published_at': '',
                'description': ''
            }
        
        try:
            request = self.youtube.videos().list(
                part='snippet,statistics',
                id=video_id
            )
            response = request.execute()
            
            if not response['items']:
                raise ValueError(f"Video {video_id} not found")
            
            video = response['items'][0]
            snippet = video['snippet']
            stats = video['statistics']
            
            return {
                'video_id': video_id,
                'title': snippet['title'],
                'channel_title': snippet['channelTitle'],
                'published_at': snippet['publishedAt'],
                'description': snippet['description'],
                'view_count': int(stats.get('viewCount', 0)),
                'like_count': int(stats.get('likeCount', 0)),
                'comment_count': int(stats.get('commentCount', 0)),
            }
        
        except Exception as e:
            print(f"메타데이터 가져오기 실패: {e}")
            return {
                'video_id': video_id,
                'title': 'Unknown',
                'channel_title': 'Unknown',
                'view_count': 0,
                'like_count': 0,
                'comment_count': 0,
                'published_at': '',
                'description': ''
            }
    
    def get_video_comments(
        self, 
        video_id: str, 
        max_results: int = 100,
        order: str = 'relevance'
    ) -> List[Dict]:
        """
        영상 댓글 가져오기
        
        Args:
            video_id: YouTube 영상 ID
            max_results: 가져올 최대 댓글 수
            order: 정렬 순서
                - 'relevance': 관련성 높은 순 (기본값)
                - 'time': 최신순
                - 'likes': 좋아요 많은 순 (API는 지원 안 함, 수동 정렬)
        
        Returns:
            댓글 리스트
        """
        if not self.youtube:
            print("YouTube API 키가 없어 댓글을 가져올 수 없습니다.")
            return []
        
        comments = []
        
        # 좋아요순 정렬을 위해 더 많은 댓글 수집 후 정렬
        fetch_count = max_results * 3 if order == 'likes' else max_results
        
        try:
            api_order = 'relevance' if order == 'likes' else order
            
            request = self.youtube.commentThreads().list(
                part='snippet',
                videoId=video_id,
                maxResults=min(fetch_count, 100),
                order=api_order,
                textFormat='plainText'
            )
            
            while request and len(comments) < fetch_count:
                response = request.execute()
                
                for item in response['items']:
                    comment = item['snippet']['topLevelComment']['snippet']
                    comments.append({
                        'text': comment['textDisplay'],
                        'author': comment['authorDisplayName'],
                        'like_count': comment['likeCount'],
                        'published_at': comment['publishedAt'],
                    })
                    
                    if len(comments) >= fetch_count:
                        break
                
                # 다음 페이지
                if 'nextPageToken' in response and len(comments) < fetch_count:
                    request = self.youtube.commentThreads().list(
                        part='snippet',
                        videoId=video_id,
                        maxResults=min(fetch_count - len(comments), 100),
                        pageToken=response['nextPageToken'],
                        order=api_order,
                        textFormat='plainText'
                    )
                else:
                    request = None
            
            # 좋아요순 정렬
            if order == 'likes':
                comments.sort(key=lambda x: x['like_count'], reverse=True)
                comments = comments[:max_results]
            
            return comments
        
        except Exception as e:
            print(f"댓글 가져오기 실패: {e}")
            return []
