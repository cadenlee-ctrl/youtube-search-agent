"""YouTube 콘텐츠 분석 에이전트

이 에이전트는 다음 기능을 제공합니다:
1. YouTube 영상의 음성을 텍스트로 추출 (Google Cloud Speech-to-Text)
2. 텍스트 오타 자동 교정 (말투 유지)
3. 콘텐츠 구조 분석 및 성공 요인 파악
4. 댓글 분석 및 시청자 반응 검토
5. 다음 콘텐츠 제안
"""

import os
from typing import Dict, List, Optional
from google.adk.agents.llm_agent import Agent
from .youtube_tools import YouTubeContentExtractor, YouTubeDataExtractor
from .analysis_tools import ContentAnalyzer


def analyze_youtube_video(
    video_url: str,
    youtube_api_key: Optional[str] = None,
    language_code: str = 'ko-KR',
    max_comments: int = 100
) -> Dict:
    """
    YouTube 영상을 종합 분석
    
    Args:
        video_url: YouTube 영상 URL
        youtube_api_key: YouTube Data API v3 키 (환경변수 YOUTUBE_API_KEY 사용 가능)
        language_code: 음성 인식 언어 코드 (기본: 한국어)
        max_comments: 분석할 최대 댓글 수
        
    Returns:
        종합 분석 결과 딕셔너리
    """
    # 도구 초기화
    content_extractor = YouTubeContentExtractor(youtube_api_key)
    data_extractor = YouTubeDataExtractor(youtube_api_key)
    analyzer = ContentAnalyzer()
    
    # 비디오 ID 추출
    video_id = content_extractor.extract_video_id(video_url)
    
    print(f"\n{'='*60}")
    print(f"YouTube 영상 분석 시작: {video_id}")
    print(f"{'='*60}\n")
    
    # 1. 메타데이터 가져오기
    print("📊 1단계: 메타데이터 수집 중...")
    metadata = data_extractor.get_video_metadata(video_id)
    print(f"   제목: {metadata['title']}")
    print(f"   조회수: {metadata['view_count']:,}회")
    print(f"   좋아요: {metadata['like_count']:,}개")
    print(f"   댓글: {metadata['comment_count']:,}개\n")
    
    # 2. 영상 음성 -> 텍스트 추출
    print("🎤 2단계: 음성을 텍스트로 변환 중...")
    print("   (영상 길이에 따라 시간이 걸릴 수 있습니다)")
    raw_transcript = content_extractor.extract_video_transcript(video_url, language_code)
    print(f"   추출된 텍스트 길이: {len(raw_transcript)}자\n")
    
    # 3. 텍스트 오타 교정
    print("✏️ 3단계: 텍스트 오타 교정 중...")
    corrected_transcript = analyzer.fix_transcript_errors(raw_transcript)
    print(f"   교정 완료\n")
    
    # 4. 콘텐츠 구조 분석
    print("🔍 4단계: 콘텐츠 구조 분석 중...")
    content_analysis = analyzer.analyze_content_structure(corrected_transcript, metadata)
    print(f"   분석 완료\n")
    
    # 5. 댓글 수집
    print("💬 5단계: 댓글 수집 중...")
    comments = data_extractor.get_video_comments(video_id, max_comments)
    print(f"   수집된 댓글: {len(comments)}개\n")
    
    # 6. 댓글 분석
    print("📝 6단계: 댓글 분석 중...")
    comment_analysis = analyzer.analyze_comments(comments, metadata)
    print(f"   분석 완료\n")
    
    # 7. 다음 콘텐츠 제안
    print("💡 7단계: 다음 콘텐츠 제안 생성 중...")
    next_content = analyzer.suggest_next_content(
        content_analysis, 
        comment_analysis, 
        metadata
    )
    print(f"   제안 완료\n")
    
    print(f"{'='*60}")
    print("✅ 분석 완료!")
    print(f"{'='*60}\n")
    
    return {
        'metadata': metadata,
        'raw_transcript': raw_transcript,
        'corrected_transcript': corrected_transcript,
        'content_analysis': content_analysis,
        'comments': comments,
        'comment_analysis': comment_analysis,
        'next_content_suggestions': next_content,
    }


def get_video_transcript(
    video_url: str,
    language_code: str = 'ko-KR',
    fix_errors: bool = True
) -> str:
    """
    YouTube 영상의 텍스트만 추출
    
    Args:
        video_url: YouTube 영상 URL
        language_code: 음성 인식 언어 코드
        fix_errors: 오타 교정 여부
        
    Returns:
        추출된 텍스트
    """
    extractor = YouTubeContentExtractor()
    analyzer = ContentAnalyzer()
    
    print("음성을 텍스트로 변환 중...")
    transcript = extractor.extract_video_transcript(video_url, language_code)
    
    if fix_errors:
        print("텍스트 오타 교정 중...")
        transcript = analyzer.fix_transcript_errors(transcript)
    
    return transcript


def get_video_comments_analysis(
    video_url: str,
    youtube_api_key: Optional[str] = None,
    max_comments: int = 100
) -> Dict:
    """
    YouTube 영상의 댓글만 분석
    
    Args:
        video_url: YouTube 영상 URL
        youtube_api_key: YouTube Data API v3 키
        max_comments: 분석할 최대 댓글 수
        
    Returns:
        댓글 분석 결과
    """
    extractor = YouTubeContentExtractor(youtube_api_key)
    data_extractor = YouTubeDataExtractor(youtube_api_key)
    analyzer = ContentAnalyzer()
    
    video_id = extractor.extract_video_id(video_url)
    
    print("메타데이터 수집 중...")
    metadata = data_extractor.get_video_metadata(video_id)
    
    print("댓글 수집 중...")
    comments = data_extractor.get_video_comments(video_id, max_comments)
    
    print("댓글 분석 중...")
    analysis = analyzer.analyze_comments(comments, metadata)
    
    return {
        'metadata': metadata,
        'comments': comments,
        'analysis': analysis,
    }


# FFmpeg 경로 자동 추가 (Windows)
import platform
if platform.system() == 'Windows':
    import os
    ffmpeg_path = r"C:\Users\caden.lee\AppData\Local\Microsoft\WinGet\Links"
    if ffmpeg_path not in os.environ.get('PATH', ''):
        os.environ['PATH'] += f";{ffmpeg_path}"


# Google Agent Kit 에이전트 설정
root_agent = Agent(
    model='gemini-2.0-flash-exp',
    name='youtube_analyzer',
    description='YouTube 콘텐츠를 분석하여 성공 요인을 파악하고 다음 콘텐츠를 제안하는 AI 에이전트',
    instruction="""당신은 YouTube 콘텐츠 분석 전문가입니다.

사용자가 YouTube URL을 제공하면 다음 함수들을 사용하여 분석하세요:

**사용 가능한 함수:**
1. `analyze_youtube_video(video_url)` - 전체 분석 (음성 추출 + 댓글 분석 + 인사이트)
2. `get_video_transcript(video_url)` - 영상 텍스트만 추출
3. `get_video_comments_analysis(video_url)` - 댓글만 분석

**중요:**
- 사용자가 "분석해줘"라고 하면 `get_video_comments_analysis` 함수를 먼저 호출하세요 (빠르고 무료)
- 영상 내용이 필요하면 `analyze_youtube_video` 함수를 호출하세요 (느리고 비용 발생)
- 함수 호출 후 결과를 한국어로 보기 좋게 정리하여 보여주세요

**출력 형식:**
- 제목, 조회수, 좋아요 등 메타데이터
- 댓글 분석 결과 (긍정/부정 반응, 주요 피드백)
- 개선 제안
- 다음 콘텐츠 아이디어

함수를 반드시 호출하여 실제 데이터를 분석하세요.""",
    tools=[analyze_youtube_video, get_video_transcript, get_video_comments_analysis],
)
