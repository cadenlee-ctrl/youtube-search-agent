"""
Notion 저장 기능
분석 결과를 Notion 페이지로 포맷팅
"""

from typing import Dict, List, Optional
import json


class NotionSaver:
    """YouTube 분석 결과를 Notion 형식으로 변환"""
    
    def __init__(self):
        """Notion 포맷터 초기화"""
        pass
    
    def save_analysis_to_notion(
        self,
        result: Dict,
        database_url: Optional[str] = None
    ) -> Dict:
        """
        분석 결과를 Notion 마크다운 형식으로 변환
        
        Args:
            result: summarize_youtube_video 결과
            database_url: Notion 데이터베이스 URL (선택)
            
        Returns:
            Notion 페이지 생성에 필요한 데이터
        """
        
        # 메타데이터
        metadata = result.get('metadata', {})
        title = metadata.get('title', result.get('video_id', 'Unknown'))
        video_id = result.get('video_id', '')
        
        # 1. 전체 자막 섹션
        full_transcript = result.get('full_transcript', '')
        timestamped_transcript = result.get('timestamped_transcript', '')
        
        # 2. 수정된 자막 (AI 요약)
        summary = result.get('summary', '')
        
        # 3. Top 50 댓글
        comments = result.get('comments', [])
        comment_text = self._format_comments(comments[:50])
        
        # 4. 분석 내용
        analysis_content = self._generate_analysis_content(result)
        
        # Notion 페이지 내용 생성
        content = f"""# 📊 YouTube 영상 분석: {title}

## 🎬 영상 정보

- **Video ID**: [{video_id}](https://youtube.com/watch?v={video_id})
- **제목**: {metadata.get('title', 'N/A')}
- **채널**: {metadata.get('channel_title', 'N/A')}
- **조회수**: {metadata.get('view_count', 0):,}회
- **좋아요**: {metadata.get('like_count', 0):,}개
- **댓글수**: {metadata.get('comment_count', 0):,}개
- **게시일**: {metadata.get('published_at', 'N/A')}

---

## 📝 1. 전체 자막 (원본)

### 타임스탬프 포함
```
{timestamped_transcript[:2000]}...
```

### 순수 텍스트
{full_transcript[:1000]}...

---

## ✏️ 2. AI 요약 및 분석

{summary}

---

## 💬 3. Top 50 댓글 (좋아요 많은 순)

{comment_text}

---

## 📈 4. 심층 분석

{analysis_content}

---

**분석 일시**: {self._get_current_time()}
**분석 도구**: YouTube Summary Agent (자막 기반)
"""

        # Notion 페이지 데이터 반환 (MCP 도구에서 사용)
        return {
            "success": True,
            "title": f"📊 {title}",
            "content": content,
            "database_url": database_url,
            "message": "Notion 페이지 데이터 생성 완료"
        }
    
    def _format_comments(self, comments: List[Dict]) -> str:
        """댓글을 Notion 형식으로 포맷팅"""
        if not comments:
            return "*댓글이 없습니다.*"
        
        formatted = []
        for i, comment in enumerate(comments, 1):
            likes = comment.get('like_count', 0)
            author = comment.get('author', 'Unknown')
            text = comment.get('text', '')
            
            formatted.append(
                f"{i}. **{author}** (👍 {likes})\n"
                f"   > {text}\n"
            )
        
        return '\n'.join(formatted)
    
    def _generate_analysis_content(self, result: Dict) -> str:
        """심층 분석 내용 생성"""
        metadata = result.get('metadata', {})
        comment_analysis = result.get('comment_analysis', {})
        
        # 성공 요인 분석
        view_count = metadata.get('view_count', 0)
        like_count = metadata.get('like_count', 0)
        comment_count = metadata.get('comment_count', 0)
        
        engagement_rate = (like_count + comment_count) / view_count * 100 if view_count > 0 else 0
        
        content = f"""### 📊 영상 메타데이터 분석

- **조회수**: {view_count:,}회
- **좋아요**: {like_count:,}개
- **댓글**: {comment_count:,}개
- **참여율**: {engagement_rate:.2f}%
- **좋아요율**: {like_count / view_count * 100 if view_count > 0 else 0:.2f}%

### 🎯 콘텐츠 성공 요인

{result.get('summary', '')}

### 💭 댓글 반응 분석

"""
        
        if comment_analysis:
            content += comment_analysis.get('analysis', '*댓글 분석 없음*')
        else:
            content += "*댓글 분석을 수행하지 않았습니다.*"
        
        return content
    
    def _get_current_time(self) -> str:
        """현재 시간 반환"""
        from datetime import datetime
        return datetime.now().strftime("%Y년 %m월 %d일 %H:%M:%S")


def save_to_notion(
    result: Dict,
    database_url: Optional[str] = None
) -> Dict:
    """
    분석 결과를 Notion에 저장하는 함수
    
    Args:
        result: summarize_youtube_video의 결과
        database_url: Notion 데이터베이스 URL (선택)
        
    Returns:
        저장 결과
    """
    saver = NotionSaver()
    return saver.save_analysis_to_notion(result, database_url)
