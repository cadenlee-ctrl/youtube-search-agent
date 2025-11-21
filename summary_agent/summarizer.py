"""
AI 요약 생성기
YouTube Summary with ChatGPT 스타일의 요약 생성
"""

import google.genai as genai
from typing import Dict, List, Optional
import os


class VideoSummarizer:
    """YouTube 영상 AI 요약 생성"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: Google API Key (없으면 환경변수 사용)
        """
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY가 필요합니다")
        
        self.client = genai.Client(api_key=self.api_key)
        self.prompts_dir = os.path.join(os.path.dirname(__file__), 'prompts')
    
    def _load_prompt(self, filename: str, **kwargs) -> str:
        """프롬프트 파일 로드 및 변수 치환"""
        try:
            with open(os.path.join(self.prompts_dir, filename), 'r', encoding='utf-8') as f:
                template = f.read()
            return template.format(**kwargs)
        except FileNotFoundError:
            raise FileNotFoundError(f"프롬프트 파일을 찾을 수 없습니다: {filename}")
    
    def generate_summary(
        self, 
        transcript: str, 
        metadata: Dict = None,
        style: str = 'detailed'
    ) -> Dict:
        """
        영상 요약 생성 (YouTube Summary 스타일)
        
        Args:
            transcript: 자막 전체 텍스트
            metadata: 영상 메타데이터 (선택)
            style: 요약 스타일 ('brief', 'detailed', 'bullet_points')
            
        Returns:
            요약 결과
        """
        # 프롬프트 파일 선택
        prompt_files = {
            'brief': 'summary_brief.txt',
            'bullet_points': 'summary_bullet_points.txt',
            'detailed': 'summary_detailed.txt'
        }
        
        prompt_file = prompt_files.get(style, 'summary_detailed.txt')
        
        # brief 스타일은 자막 길이 제한
        if style == 'brief':
            transcript_truncated = transcript[:3000] + "..." if len(transcript) > 3000 else transcript
            prompt = self._load_prompt(prompt_file, transcript=transcript_truncated)
        else:
            prompt = self._load_prompt(prompt_file, transcript=transcript)

        try:
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=prompt
            )
            
            summary_text = response.text
            
            return {
                'summary': summary_text,
                'style': style,
                'original_length': len(transcript),
                'summary_length': len(summary_text),
                'compression_ratio': f"{len(summary_text) / len(transcript) * 100:.1f}%"
            }
            
        except Exception as e:
            raise Exception(f"요약 생성 실패: {str(e)}")
    
    def generate_key_moments(
        self, 
        segments: List[Dict]
    ) -> List[Dict]:
        """
        영상의 주요 순간 추출 (타임스탬프 포함)
        
        Args:
            segments: 시간대별 자막 세그먼트
            
        Returns:
            주요 순간 리스트
        """
        key_moments = []
        
        for i, segment in enumerate(segments):
            prompt = self._load_prompt('key_moments.txt', segment_text=segment['text'])

            try:
                response = self.client.models.generate_content(
                    model='gemini-2.0-flash-exp',
                    contents=prompt
                )
                
                minutes = int(segment['start_time'] // 60)
                seconds = int(segment['start_time'] % 60)
                
                key_moments.append({
                    'timestamp': f"{minutes:02d}:{seconds:02d}",
                    'time_seconds': segment['start_time'],
                    'description': response.text.strip(),
                })
                
            except Exception as e:
                print(f"세그먼트 {i} 요약 실패: {e}")
                continue
        
        return key_moments
    
    def answer_question(
        self, 
        transcript: str, 
        question: str
    ) -> str:
        """
        자막 내용 기반 질문 답변
        
        Args:
            transcript: 자막 전체 텍스트
            question: 사용자 질문
            
        Returns:
            답변 텍스트
        """
        prompt = self._load_prompt('question_answer.txt', transcript=transcript, question=question)

        try:
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=prompt
            )
            
            return response.text
            
        except Exception as e:
            raise Exception(f"질문 답변 실패: {str(e)}")
    
    def analyze_comments(
        self, 
        comments: List[Dict],
        metadata: Dict = None
    ) -> Dict:
        """
        댓글 AI 분석
        
        Args:
            comments: 댓글 리스트
            metadata: 영상 메타데이터
            
        Returns:
            댓글 분석 결과
        """
        if not comments:
            return {'error': '분석할 댓글이 없습니다.'}
        
        # 댓글 텍스트 추출 (좋아요 정보 포함)
        comment_texts = []
        for c in comments[:50]:  # 상위 50개만
            likes = c.get('like_count', 0)
            like_info = f" (👍 {likes})" if likes > 0 else ""
            comment_texts.append(f"{c['text']}{like_info}")
        
        comments_str = '\n'.join([f"- {text}" for text in comment_texts])
        
        video_title = metadata.get('title', 'Unknown') if metadata else 'Unknown'
        prompt = self._load_prompt('comment_analysis.txt', video_title=video_title, comments=comments_str)

        try:
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=prompt
            )
            
            return {
                'analysis': response.text,
                'total_comments': len(comments),
                'analyzed_comments': len(comment_texts),
            }
            
        except Exception as e:
            raise Exception(f"댓글 분석 실패: {str(e)}")
