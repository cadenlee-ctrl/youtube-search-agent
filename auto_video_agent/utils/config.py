"""
Config 유틸리티

환경 변수 및 설정 관리
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# .env 파일 로드
env_path = Path(".env")
if env_path.exists():
    load_dotenv(env_path)


class Config:
    """설정 클래스"""
    
    # API Keys
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    UNSPLASH_ACCESS_KEY: str = os.getenv("UNSPLASH_ACCESS_KEY", "")
    NOTION_TOKEN: str = os.getenv("NOTION_TOKEN", "")
    NOTION_DATABASE_ID: str = os.getenv("NOTION_DATABASE_ID", "")
    
    # Google Cloud TTS
    GOOGLE_APPLICATION_CREDENTIALS: str = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")
    
    # YouTube OAuth
    YOUTUBE_CLIENT_SECRET: str = os.getenv("YOUTUBE_CLIENT_SECRET", "client_secret.json")
    
    # Gemini 모델
    GEMINI_MODEL: str = "gemini-2.0-flash-exp"
    
    # 뉴스 설정
    NEWS_CATEGORY: str = "business"  # business, technology, general
    NEWS_LIMIT: int = 5
    NEWS_LANGUAGE: str = "ko"
    NEWS_COUNTRY: str = "kr"
    
    # 영상 설정
    VIDEO_DURATION: int = 90  # 초
    VIDEO_RESOLUTION: str = "1920x1080"
    VIDEO_FPS: int = 24
    
    # TTS 설정
    TTS_VOICE_ID: str = "ko-KR-Neural2-A"  # 여성 음성
    TTS_SPEED: float = 1.0
    
    # 이미지 설정
    IMAGE_COUNT: int = 5
    IMAGE_ORIENTATION: str = "landscape"
    
    # YouTube 설정
    YOUTUBE_PRIVACY: str = "public"  # public, unlisted, private
    YOUTUBE_CATEGORY: str = "25"  # News & Politics
    
    # 스케줄 설정
    SCHEDULE_TIMES: list = ["09:00", "13:00", "18:00"]  # 하루 3회
    
    @classmethod
    def validate(cls) -> bool:
        """
        필수 API 키 검증
        
        Returns:
            모든 필수 키가 설정되어 있으면 True
        """
        required_keys = [
            "GOOGLE_API_KEY",
        ]
        
        missing = []
        for key in required_keys:
            if not getattr(cls, key):
                missing.append(key)
        
        if missing:
            print(f"⚠️ 누락된 필수 API 키: {', '.join(missing)}")
            return False
        
        return True
    
    @classmethod
    def get(cls, key: str, default: Optional[str] = None) -> str:
        """
        설정 값 가져오기
        
        Args:
            key: 설정 키
            default: 기본값
            
        Returns:
            설정 값
        """
        return getattr(cls, key, default)


# Config 인스턴스 (싱글톤)
config = Config()
