"""
YouTube 자막 추출기
YouTube Summary with ChatGPT와 동일한 방식
"""

from youtube_transcript_api import YouTubeTranscriptApi
import re
import os
import google.genai as genai
from typing import Dict, List, Optional


class TranscriptExtractor:
    """YouTube 자막 추출 (다운로드 없이 초고속)"""
    
    def __init__(self):
        """LLM 기반 오타 교정을 위한 Gemini 클라이언트 초기화"""
        self.api_key = os.getenv('GOOGLE_API_KEY')
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None
    
    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """YouTube URL에서 video ID 추출"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/shorts\/)([^&\n?#]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def get_transcript(
        self, 
        video_url: str, 
        languages: List[str] = ['ko', 'en']
    ) -> Dict:
        """
        YouTube 자막 가져오기
        
        YouTube Summary with ChatGPT와 동일한 방식:
        1. 자막이 있으면 가져오기 (1~2초)
        2. 없으면 자동 생성 자막 사용
        3. 번역 가능한 경우 한국어로 번역
        
        Args:
            video_url: YouTube 영상 URL
            languages: 선호 언어 리스트
            
        Returns:
            자막 데이터 및 전체 텍스트
        """
        video_id = self.extract_video_id(video_url)
        if not video_id:
            raise ValueError("Invalid YouTube URL")
        
        try:
            api = YouTubeTranscriptApi()
            transcript = None
            used_language = None
            
            # 선호 언어로 자막 시도
            for lang in languages:
                try:
                    transcript = api.fetch(video_id, [lang])
                    used_language = lang
                    break
                except:
                    continue
            
            # 기본 자막 시도
            if not transcript:
                try:
                    transcript = api.fetch(video_id)
                    used_language = transcript.language_code
                except Exception as e:
                    raise Exception(f"자막을 찾을 수 없습니다: {str(e)}")
            
            # 데이터 추출
            snippets = transcript.snippets
            full_text = " ".join([s.text for s in snippets])
            
            # LLM 기반 오타 교정 (자동 생성 자막인 경우)
            if transcript.is_generated and self.client:
                print("   🔧 자동 생성 자막 오타 교정 중...")
                try:
                    full_text = self._correct_typos(full_text, transcript.language_code)
                    print("   ✅ 오타 교정 완료!")
                except Exception as e:
                    print(f"   ⚠️ 오타 교정 실패 (원본 사용): {e}")
            
            # 타임스탬프 포함 텍스트 (YouTube Summary 스타일)
            timestamped_text = []
            for snippet in snippets:
                minutes = int(snippet.start // 60)
                seconds = int(snippet.start % 60)
                timestamp = f"[{minutes:02d}:{seconds:02d}]"
                timestamped_text.append(f"{timestamp} {snippet.text}")
            
            return {
                'video_id': video_id,
                'language': transcript.language,
                'language_code': transcript.language_code,
                'is_generated': transcript.is_generated,
                'full_text': full_text,
                'timestamped_text': '\n'.join(timestamped_text),
                'snippets': [
                    {
                        'text': s.text,
                        'start': s.start,
                        'duration': s.duration
                    } 
                    for s in snippets
                ],
                'duration': snippets[-1].start + snippets[-1].duration if snippets else 0,
                'word_count': len(full_text.split()),
            }
            
        except Exception as e:
            raise Exception(f"자막 추출 실패: {str(e)}")
    
    def get_transcript_segments(
        self, 
        video_url: str, 
        segment_duration: int = 300
    ) -> List[Dict]:
        """
        자막을 시간대별로 분할 (긴 영상용)
        
        Args:
            video_url: YouTube 영상 URL
            segment_duration: 각 세그먼트 길이 (초, 기본 5분)
            
        Returns:
            시간대별 자막 세그먼트 리스트
        """
        result = self.get_transcript(video_url)
        snippets = result['snippets']
        
        segments = []
        current_segment = {
            'start_time': 0,
            'end_time': 0,
            'text': '',
            'snippets': []
        }
        
        for snippet in snippets:
            if snippet['start'] >= current_segment['start_time'] + segment_duration:
                # 현재 세그먼트 완료
                if current_segment['text']:
                    segments.append(current_segment)
                
                # 새 세그먼트 시작
                current_segment = {
                    'start_time': snippet['start'],
                    'end_time': snippet['start'] + snippet['duration'],
                    'text': snippet['text'],
                    'snippets': [snippet]
                }
            else:
                # 현재 세그먼트에 추가
                current_segment['end_time'] = snippet['start'] + snippet['duration']
                current_segment['text'] += ' ' + snippet['text']
                current_segment['snippets'].append(snippet)
        
        # 마지막 세그먼트 추가
        if current_segment['text']:
            segments.append(current_segment)
        
        return segments    
    def _correct_typos(self, text: str, language_code: str) -> str:
        """
        LLM을 사용한 자막 오타 교정
        
        Args:
            text: 원본 자막 텍스트
            language_code: 언어 코드 (ko, en 등)
            
        Returns:
            교정된 텍스트
        """
        # 텍스트가 너무 길면 청크로 분할 (8000자 단위)
        max_chunk_size = 8000
        if len(text) <= max_chunk_size:
            chunks = [text]
        else:
            # 문장 단위로 분할
            sentences = text.split('. ')
            chunks = []
            current_chunk = ""
            
            for sentence in sentences:
                if len(current_chunk) + len(sentence) < max_chunk_size:
                    current_chunk += sentence + ". "
                else:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = sentence + ". "
            
            if current_chunk:
                chunks.append(current_chunk.strip())
        
        # 각 청크 교정
        corrected_chunks = []
        for i, chunk in enumerate(chunks):
            if len(chunks) > 1:
                print(f"      청크 {i+1}/{len(chunks)} 교정 중...")
            
            lang_instruction = {
                'ko': '한국어',
                'en': 'English',
                'ja': '日本語',
                'zh': '中文'
            }.get(language_code, language_code)
            
            prompt = f"""다음은 YouTube 자동 생성 자막입니다. 오타와 맞춤법을 교정하되, 원본의 의미와 어투는 그대로 유지하세요.

**원칙:**
1. 맞춤법과 띄어쓰기만 수정
2. 문장 구조나 표현은 변경하지 않음
3. 원본 텍스트의 길이와 유사하게 유지
4. 교정된 텍스트만 출력 (설명 없이)

**언어:** {lang_instruction}

**원본 자막:**
{chunk}

**교정된 자막:**"""

            try:
                response = self.client.models.generate_content(
                    model='gemini-2.0-flash-exp',  # 빠른 모델 사용
                    contents=prompt
                )
                corrected_chunks.append(response.text.strip())
            except Exception as e:
                print(f"      ⚠️ 청크 {i+1} 교정 실패, 원본 사용")
                corrected_chunks.append(chunk)
        
        return " ".join(corrected_chunks)