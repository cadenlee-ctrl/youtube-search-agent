"""
News Tools - 뉴스 수집 및 검증 도구
순수 Python 함수 (summary_agent 스타일)
"""

import os
import json
import requests
from datetime import datetime


def collect_trending_economic_news(category: str = "기술", limit: int = 1) -> dict:
    """
    최신 뉴스 수집 (경제, 기술, 과학, 스포츠 등)
    
    Args:
        category: 뉴스 카테고리 (경제=business, 기술=technology, 과학=science, 스포츠=sports, 건강=health, 엔터=entertainment)
        limit: 수집할 뉴스 개수
        
    Returns:
        뉴스 데이터 딕셔너리
    """
    print(f"📰 뉴스 수집 중... (카테고리: {category}, 개수: {limit})")
    
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        raise ValueError("❌ NEWS_API_KEY가 .env 파일에 설정되지 않았습니다.")
    
    # 카테고리 매핑 (한글 -> 영어)
    category_map = {
        "경제": "business",
        "기술": "technology",
        "과학": "science",
        "스포츠": "sports",
        "건강": "health",
        "엔터": "entertainment",
        "엔터테인먼트": "entertainment"
    }
    
    news_category = category_map.get(category, category)
    
    # NewsAPI.org 호출
    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "country": "us",
        "category": news_category,
        "pageSize": limit,
        "apiKey": api_key
    }
    
    print(f"🌐 NewsAPI 요청: {url}")
    print(f"📋 파라미터: country=us, category={news_category}, pageSize={limit}")
    
    response = requests.get(url, params=params, timeout=10)
    print(f"📡 응답 상태 코드: {response.status_code}")
    
    response.raise_for_status()
    data = response.json()
    
    print(f"📊 API 응답 전체: {json.dumps(data, indent=2, ensure_ascii=False)}")
    
    # API 오류 체크
    if data.get("status") != "ok":
        error_msg = data.get("message", "Unknown error")
        error_code = data.get("code", "Unknown code")
        raise Exception(f"NewsAPI 오류 [{error_code}]: {error_msg}")
    
    articles = data.get('articles', [])
    total_results = data.get('totalResults', 0)
    print(f"✅ {len(articles)}개 뉴스 수집 완료 (전체 결과: {total_results}개)")
    
    if not articles:
        raise Exception("⚠️ NewsAPI에서 뉴스를 가져오지 못했습니다. country 또는 category를 확인하세요.")
    
    return data


def validate_news_content(news_data: dict) -> dict:
    """
    뉴스 품질 검증
    
    Args:
        news_data: 검증할 뉴스 데이터
        
    Returns:
        검증 결과 (score 포함)
    """
    print("🔍 뉴스 품질 검증 중...")
    
    score = 0
    
    # 제목 존재
    if news_data.get("title"):
        score += 30
    
    # 본문 길이
    content = news_data.get("content") or ""
    if len(content) > 100:
        score += 40
    
    # 출처 존재
    if news_data.get("source"):
        score += 30
    
    result = {
        "valid": score >= 60,
        "score": score,
        "news_data": news_data
    }
    
    print(f"{'✅' if result['valid'] else '❌'} 검증 완료 (점수: {score}/100)")
    return result
