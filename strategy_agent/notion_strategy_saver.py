"""
Strategy Agent 전용 Notion 저장
전략 분석 결과를 Notion에 저장
"""

import os
import requests
from typing import Dict
from datetime import datetime


def save_strategy_to_notion(
    video_data: Dict,
    strategy_analysis: str
) -> Dict:
    """
    전략 분석 결과를 Notion에 저장
    
    Args:
        video_data: analyze_video_tool의 결과 (메타데이터 + 요약 + 댓글)
        strategy_analysis: Strategy Agent의 전략 분석 결과
        
    Returns:
        저장 결과 (success, url, message)
    """
    print(f"\n📝 Notion에 전략 분석 저장 중...")
    
    try:
        # 메타데이터
        metadata = video_data.get('metadata', {})
        video_id = video_data.get('video_id', '')
        title = metadata.get('title', 'Unknown Video')
        
        # Notion 페이지 제목
        page_title = f"🎯 전략 분석: {title}"
        
        # Notion 페이지 내용
        content = _format_strategy_content(video_data, strategy_analysis)
        
        print(f"   제목: {page_title}")
        print(f"   내용: {len(content)}자")
        
        # 환경변수
        notion_token = os.getenv("NOTION_TOKEN")
        parent_page_id = os.getenv("NOTION_PARENT_PAGE_ID")
        
        if not notion_token or not parent_page_id:
            return {
                "success": False,
                "error": "환경변수 필요",
                "message": "NOTION_TOKEN, NOTION_PARENT_PAGE_ID 설정 필요"
            }
        
        # 내용 분할 (1900자 단위)
        chunks = _split_content(content)
        print(f"   블록: {len(chunks)}개")
        
        headers = {
            "Authorization": f"Bearer {notion_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        
        page_data = {
            "parent": {"type": "page_id", "page_id": parent_page_id.replace("-", "")},
            "properties": {
                "title": {"title": [{"text": {"content": page_title[:100]}}]}
            },
            "children": [
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": chunk}}]}
                }
                for chunk in chunks[:100]
            ]
        }
        
        print(f"   🚀 API 호출...")
        response = requests.post(
            "https://api.notion.com/v1/pages",
            headers=headers,
            json=page_data,
            timeout=30
        )
        
        if response.status_code == 200:
            page_url = response.json().get('url', '')
            print(f"   ✅ 성공!")
            print(f"   URL: {page_url}")
            return {
                "success": True,
                "url": page_url,
                "message": f"전략 분석 페이지 생성 완료"
            }
        else:
            error_msg = response.json().get('message', response.text)
            print(f"   ❌ 실패: {error_msg[:200]}")
            return {
                "success": False,
                "error": error_msg,
                "message": f"Notion API 오류: {error_msg[:200]}"
            }
            
    except Exception as e:
        print(f"   ❌ 예외: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": f"Notion 저장 실패: {str(e)}"
        }


def _format_strategy_content(video_data: Dict, strategy_analysis: str) -> str:
    """전략 분석 Notion 페이지 내용 생성"""
    metadata = video_data.get('metadata', {})
    video_id = video_data.get('video_id', '')
    summary = video_data.get('summary', '')
    comment_analysis = video_data.get('comment_analysis', {})
    
    # 현재 시간
    now = datetime.now().strftime("%Y년 %m월 %d일 %H:%M:%S")
    
    content = f"""# 🎯 YouTube 채널 전략 분석

---

## 📊 영상 기본 정보

**Video ID**: [{video_id}](https://youtube.com/watch?v={video_id})
**제목**: {metadata.get('title', 'N/A')}
**채널**: {metadata.get('channel_title', 'N/A')}

### 성과 지표
- 조회수: {metadata.get('view_count', 0):,}회
- 좋아요: {metadata.get('like_count', 0):,}개
- 댓글: {metadata.get('comment_count', 0):,}개
- 게시일: {metadata.get('published_at', 'N/A')}

---

## 🎬 콘텐츠 요약

{summary}

---

## 💬 시청자 반응 분석

{comment_analysis.get('analysis', '*댓글 분석 없음*')}

---

## 🚀 전략 분석 및 제안

{strategy_analysis}

---

**분석 일시**: {now}
**분석 도구**: YouTube Strategy Agent (gemini-3-pro-preview)
**분석 모델**: 10년 경력 콘텐츠 전략가 + 데이터 분석 전문가
"""
    
    return content


def _split_content(content: str, max_size: int = 1900) -> list:
    """내용을 Notion API 제한에 맞게 분할"""
    chunks = []
    remaining = content
    
    while remaining:
        if len(remaining) <= max_size:
            chunks.append(remaining)
            break
        
        # 줄바꿈 기준 분할
        split_pos = remaining.rfind('\n', 0, max_size)
        if split_pos == -1:
            split_pos = max_size
        
        chunks.append(remaining[:split_pos])
        remaining = remaining[split_pos:].lstrip()
    
    return chunks
