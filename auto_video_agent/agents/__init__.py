"""
Multi-Agent 구조

각 Agent는 특정 역할을 전문적으로 담당합니다:
- News Collector: 뉴스 수집 및 검증
- Content Creator: 스크립트, 음성, 이미지 생성
- Video Producer: 영상 편집 및 합성
- Publisher: 메타데이터 생성 및 업로드
"""

from .news_collector_agent import news_collector_agent
from .content_creator_agent import content_creator_agent
from .video_producer_agent import video_producer_agent
from .publisher_agent import publisher_agent

__all__ = [
    "news_collector_agent",
    "content_creator_agent",
    "video_producer_agent",
    "publisher_agent"
]
