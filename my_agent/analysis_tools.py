"""AI 기반 콘텐츠 분석 도구"""

from typing import Dict, List
from google import genai
from google.genai import types


class ContentAnalyzer:
    """Gemini를 사용한 YouTube 콘텐츠 분석"""
    
    def __init__(self, model_name: str = 'gemini-2.0-flash-exp'):
        """
        Args:
            model_name: 사용할 Gemini 모델
        """
        self.client = genai.Client()
        self.model_name = model_name
    
    def fix_transcript_errors(self, text: str) -> str:
        """
        텍스트의 오타를 수정하되 말투는 유지
        
        Args:
            text: 원본 텍스트
            
        Returns:
            오타가 수정된 텍스트
        """
        prompt = f"""다음은 음성 인식으로 추출한 텍스트입니다.
오타와 띄어쓰기 오류를 수정해주세요.
단, 화자의 말투, 어투, 표현 방식은 절대 변경하지 마세요.

**중요 규칙:**
1. 맞춤법과 띄어쓰기만 수정
2. 구어체를 문어체로 바꾸지 말 것
3. 화자의 독특한 표현이나 말투 유지
4. 추가 설명이나 해석 없이 수정된 텍스트만 출력

원본 텍스트:
{text}

수정된 텍스트:"""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )
        
        return response.text.strip()
    
    def analyze_content_structure(self, transcript: str, metadata: Dict) -> Dict:
        """
        콘텐츠의 구조를 분석하고 성공 요인 파악
        
        Args:
            transcript: 영상 텍스트
            metadata: 영상 메타데이터
            
        Returns:
            분석 결과 딕셔너리
        """
        prompt = f"""YouTube 영상의 콘텐츠를 분석해주세요.

**영상 정보:**
- 제목: {metadata.get('title', 'N/A')}
- 조회수: {metadata.get('view_count', 0):,}
- 좋아요: {metadata.get('like_count', 0):,}
- 댓글: {metadata.get('comment_count', 0):,}

**영상 스크립트:**
{transcript[:3000]}{'...' if len(transcript) > 3000 else ''}

다음 항목을 분석해주세요:

1. **콘텐츠 구조 분석**
   - 인트로/도입부 특징
   - 본문 전개 방식
   - 마무리/클로징 스타일
   - 전체 구성의 흐름

2. **성공 요인 분석**
   - 조회수가 높은/낮은 이유
   - 시청자 참여를 유도하는 요소
   - 차별화 포인트
   - 개선 가능한 부분

3. **핵심 키워드 및 주제**
   - 주요 키워드 5개
   - 핵심 메시지
   - 타겟 오디언스

JSON 형식으로 답변해주세요."""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type='application/json'
            )
        )
        
        import json
        return json.loads(response.text)
    
    def analyze_comments(self, comments: List[Dict], metadata: Dict) -> Dict:
        """
        댓글을 분석하여 시청자 반응 파악
        
        Args:
            comments: 댓글 리스트
            metadata: 영상 메타데이터
            
        Returns:
            댓글 분석 결과
        """
        # 상위 댓글 선별 (좋아요 많은 순)
        top_comments = sorted(
            comments, 
            key=lambda x: x.get('like_count', 0), 
            reverse=True
        )[:50]
        
        comments_text = "\n".join([
            f"- {c['text']} (좋아요: {c.get('like_count', 0)})"
            for c in top_comments
        ])
        
        prompt = f"""YouTube 영상의 댓글을 분석해주세요.

**영상 정보:**
- 제목: {metadata.get('title', 'N/A')}
- 총 댓글 수: {metadata.get('comment_count', 0):,}

**주요 댓글 ({len(top_comments)}개):**
{comments_text}

다음 항목을 분석해주세요:

1. **전반적인 반응**
   - 긍정적 반응 요약
   - 부정적 반응 요약
   - 중립적/질문 댓글

2. **자주 언급되는 주제**
   - 시청자들이 주목한 포인트
   - 반복되는 피드백

3. **개선 제안**
   - 댓글에서 나타난 불만/요청사항
   - 시청자가 원하는 콘텐츠

4. **참여도 평가**
   - 댓글의 질적 수준
   - 커뮤니티 활성화 정도

JSON 형식으로 답변해주세요."""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type='application/json'
            )
        )
        
        import json
        return json.loads(response.text)
    
    def suggest_next_content(
        self, 
        content_analysis: Dict, 
        comment_analysis: Dict,
        metadata: Dict
    ) -> Dict:
        """
        분석 결과를 바탕으로 다음 콘텐츠 제안
        
        Args:
            content_analysis: 콘텐츠 구조 분석 결과
            comment_analysis: 댓글 분석 결과
            metadata: 영상 메타데이터
            
        Returns:
            다음 콘텐츠 제안
        """
        import json
        
        prompt = f"""YouTube 콘텐츠 분석 결과를 바탕으로 다음 콘텐츠를 제안해주세요.

**현재 영상 정보:**
- 제목: {metadata.get('title', 'N/A')}
- 조회수: {metadata.get('view_count', 0):,}

**콘텐츠 분석 결과:**
{json.dumps(content_analysis, ensure_ascii=False, indent=2)}

**댓글 분석 결과:**
{json.dumps(comment_analysis, ensure_ascii=False, indent=2)}

다음 항목을 제안해주세요:

1. **다음 콘텐츠 주제 제안 (3개)**
   - 주제명
   - 제안 이유
   - 예상 타겟 오디언스
   - 차별화 포인트

2. **콘텐츠 개선 방안**
   - 유지해야 할 강점
   - 개선이 필요한 부분
   - 구체적인 실행 방안

3. **예상 효과**
   - 조회수 증대 가능성
   - 시청자 참여 향상 방안

JSON 형식으로 답변해주세요."""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type='application/json'
            )
        )
        
        return json.loads(response.text)
