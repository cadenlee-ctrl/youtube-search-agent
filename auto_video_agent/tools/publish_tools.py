"""
Publish Tools - 발행 도구
순수 Python 함수
"""

import os
import json
from typing import List
from datetime import datetime
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import pickle
import time


# YouTube API OAuth 2.0 스코프
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']


def get_youtube_client():
    """
    OAuth 2.0 인증을 통한 YouTube API 클라이언트 생성
    
    Returns:
        YouTube API 클라이언트
    """
    creds = None
    token_file = 'token.pickle'
    
    # 저장된 토큰이 있으면 로드
    if os.path.exists(token_file):
        with open(token_file, 'rb') as token:
            creds = pickle.load(token)
    
    # 토큰이 없거나 유효하지 않으면 새로 생성
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 토큰 갱신 중...")
            creds.refresh(Request())
        else:
            # OAuth 2.0 클라이언트 시크릿 파일이 있어야 함
            client_secret_file = os.getenv('YOUTUBE_CLIENT_SECRET_FILE', 'client_secret.json')
            
            if not os.path.exists(client_secret_file):
                raise FileNotFoundError(
                    f"OAuth 2.0 클라이언트 시크릿 파일이 없습니다: {client_secret_file}\n"
                    "Google Cloud Console에서 OAuth 2.0 클라이언트 ID를 생성하고\n"
                    "client_secret.json 파일을 다운로드해주세요.\n"
                    "참고: https://developers.google.com/youtube/v3/guides/authentication"
                )
            
            print("🔐 OAuth 2.0 인증 시작...")
            flow = InstalledAppFlow.from_client_secrets_file(
                client_secret_file, SCOPES)
            
            # 로컬 서버가 작동하지 않을 경우를 대비한 대체 방법
            try:
                # 방법 1: 로컬 서버 시도 (포트 8080)
                creds = flow.run_local_server(port=8080, open_browser=True)
            except Exception as e:
                print(f"⚠️  로컬 서버 오류: {e}")
                print("\n대체 방법: 수동 인증")
                print("=" * 60)
                auth_url, _ = flow.authorization_url(prompt='consent')
                print(f"\n1. 다음 URL을 브라우저에서 열어주세요:")
                print(f"\n{auth_url}\n")
                print("2. Google 계정 로그인 및 권한 승인")
                print("3. 리다이렉트된 URL 전체를 복사하여 붙여넣기")
                print("   (예: http://localhost/?code=...&scope=...)")
                print()
                code_url = input("리다이렉트 URL 입력: ").strip()
                
                # URL에서 code 추출
                from urllib.parse import urlparse, parse_qs
                parsed = urlparse(code_url)
                code = parse_qs(parsed.query).get('code', [None])[0]
                
                if not code:
                    raise ValueError("인증 코드를 찾을 수 없습니다")
                
                flow.fetch_token(code=code)
                creds = flow.credentials
        
        # 토큰 저장
        with open(token_file, 'wb') as token:
            pickle.dump(creds, token)
        print("✅ 토큰 저장 완료")
    
    return build('youtube', 'v3', credentials=creds)


def generate_youtube_metadata(news_title: str, script_data: dict, keywords: List[str]) -> dict:
    """
    YouTube 메타데이터 생성
    
    Args:
        news_title: 뉴스 제목
        script_data: 스크립트 데이터
        keywords: 키워드 리스트
        
    Returns:
        title, description, tags 포함 딕셔너리
    """
    print("📋 YouTube 메타데이터 생성 중...")
    
    title = news_title[:100]  # YouTube title max 100 characters
    
    # 스크립트에서 설명 생성
    intro = script_data.get('intro', '')
    main_content = script_data.get('main_content', '')
    
    description = f"""🔔 {news_title}

{intro[:200]}

{main_content[:300]}

📌 주요 키워드: {', '.join(keywords[:5])}

#경제뉴스 #AI #자동영상 #뉴스"""
    
    description = description[:5000]  # YouTube description max 5000 characters
    
    tags = ["경제", "뉴스", "경제뉴스"] + keywords
    tags = [tag[:30] for tag in tags]  # Each tag max 30 characters
    
    metadata = {
        "title": title,
        "description": description,
        "tags": tags[:15],  # Max 15 tags
        "category": "25"  # News & Politics category
    }
    
    print(f"✅ 메타데이터 생성 완료")
    print(f"   Title: {title}")
    print(f"   Tags: {', '.join(tags[:5])}")
    return metadata


def upload_to_youtube(video_path: str, metadata: dict, privacy: str = "public") -> dict:
    """
    YouTube 업로드 (OAuth 2.0 인증 사용)
    
    Args:
        video_path: 영상 파일 경로
        metadata: 메타데이터
        privacy: 공개 설정 (public, private, unlisted)
        
    Returns:
        youtube_url 포함 딕셔너리
    """
    print("📤 YouTube 업로드 중...")
    print(f"   Video: {video_path}")
    print(f"   Privacy: {privacy}")
    
    # 파일 존재 확인
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"비디오 파일을 찾을 수 없습니다: {video_path}")
    
    # 파일 크기 확인
    file_size = os.path.getsize(video_path)
    print(f"   File size: {file_size / 1024 / 1024:.2f} MB")
    
    try:
        # YouTube API 클라이언트 초기화 (OAuth 2.0)
        youtube = get_youtube_client()
        
        # 비디오 메타데이터 설정
        body = {
            'snippet': {
                'title': metadata['title'],
                'description': metadata['description'],
                'tags': metadata['tags'],
                'categoryId': metadata['category']
            },
            'status': {
                'privacyStatus': privacy,
                'selfDeclaredMadeForKids': False
            }
        }
        
        # 미디어 파일 업로드 설정 (Resumable upload)
        media = MediaFileUpload(
            video_path,
            mimetype='video/*',
            resumable=True,
            chunksize=1024 * 1024  # 1MB chunks
        )
        
        print("   업로드 시작...")
        start_time = time.time()
        
        # 업로드 요청
        request = youtube.videos().insert(
            part='snippet,status',
            body=body,
            media_body=media
        )
        
        # Resumable upload 실행
        response = None
        last_progress = 0
        
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                if progress > last_progress + 10:  # 10% 단위로 출력
                    print(f"   Progress: {progress}%")
                    last_progress = progress
        
        elapsed_time = time.time() - start_time
        
        video_id = response['id']
        youtube_url = f"https://www.youtube.com/watch?v={video_id}"
        
        print(f"✅ 업로드 완료!")
        print(f"   Video ID: {video_id}")
        print(f"   URL: {youtube_url}")
        print(f"   Upload time: {elapsed_time:.1f} seconds")
        
        return {
            "youtube_url": youtube_url,
            "video_id": video_id,
            "privacy": privacy,
            "upload_time": elapsed_time,
            "file_size_mb": file_size / 1024 / 1024
        }
        
    except HttpError as e:
        error_content = e.content.decode('utf-8') if e.content else str(e)
        print(f"❌ YouTube API 오류: {e.resp.status}")
        print(f"   Error: {error_content}")
        raise
    
    except Exception as e:
        print(f"❌ 업로드 실패: {str(e)}")
        raise



def save_to_notion(production_data: dict) -> dict:
    """
    Notion에 제작 기록 저장
    
    Args:
        production_data: 제작 정보
        
    Returns:
        notion_page_url 포함 딕셔너리
    """
    print("📝 Notion 기록 저장 중...")
    
    # 실제로는 Notion API 호출
    notion_url = "https://notion.so/sample-page"
    
    print(f"✅ Notion 저장 완료 (샘플): {notion_url}")
    
    return {
        "notion_page_url": notion_url,
        "saved_at": datetime.now().isoformat()
    }
