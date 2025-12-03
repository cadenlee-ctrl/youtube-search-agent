"""
YouTube Summary Agent
YouTube Summary with ChatGPT 스타일의 빠른 요약 에이전트
"""

import os
from dotenv import load_dotenv
from typing import Dict, Optional
from google.adk.agents.llm_agent import Agent
from .transcript_extractor import TranscriptExtractor
from .summarizer import VideoSummarizer
from .youtube_data import YouTubeDataExtractor
from .notion_saver import save_to_notion
from .notion_mcp_tool import save_analysis_to_notion

# 환경변수 로드 (프로젝트 루트의 .env 파일)
load_dotenv()


def summarize_youtube_video_tool(
    video_url: str,
    style: str = 'detailed',
    include_comments: bool = True,
    max_comments: int = 100,
    comment_order: str = 'likes'
) -> Dict:
    """
    YouTube 영상 빠른 요약 (자막 + 댓글 분석)
    
    YouTube Summary with ChatGPT와 동일한 방식:
    - 영상 다운로드 없음
    - 자막만 추출하여 AI 요약
    - 초고속 처리
    - 댓글 분석 포함
    
    Args:
        video_url: YouTube 영상 URL
        style: 요약 스타일
            - 'brief': 3-5문장 간단 요약
            - 'detailed': 상세 요약 (기본값)
            - 'bullet_points': 주요 포인트만
        include_comments: 댓글 분석 포함 여부
        max_comments: 분석할 최대 댓글 수
        comment_order: 댓글 정렬 순서
            - 'likes': 좋아요 많은 순 (기본값)
            - 'relevance': 관련성 높은 순
            - 'time': 최신순
            
    Returns:
        요약 결과 딕셔너리
    """
    print(f"\n{'='*60}")
    print("⚡ YouTube 빠른 요약 시작")
    print(f"{'='*60}\n")
    
    # 1. 자막 추출 (1~2초)
    print("📄 1단계: 자막 추출 중... (영상 다운로드 없음)")
    extractor = TranscriptExtractor()
    
    try:
        transcript_data = extractor.get_transcript(video_url)
        video_id = transcript_data['video_id']
        print(f"   ✅ 자막 추출 완료!")
        print(f"   언어: {transcript_data['language']} ({transcript_data['language_code']})")
        print(f"   길이: {transcript_data['duration']:.0f}초")
        print(f"   단어 수: {transcript_data['word_count']:,}개\n")
        
    except Exception as e:
        return {
            'error': str(e),
            'message': '이 영상에는 자막이 없습니다. 자막이 있는 영상만 요약할 수 있습니다.',
        }
    
    # 2. 메타데이터 & 댓글 수집
    metadata = None
    comments = []
    comment_analysis = None
    
    if include_comments:
        print("📊 2단계: 메타데이터 및 댓글 수집 중...")
        data_extractor = YouTubeDataExtractor()
        
        metadata = data_extractor.get_video_metadata(video_id)
        print(f"   제목: {metadata['title']}")
        print(f"   조회수: {metadata['view_count']:,}회")
        print(f"   좋아요: {metadata['like_count']:,}개")
        
        order_name = {
            'likes': '좋아요 많은 순',
            'relevance': '관련성 높은 순',
            'time': '최신순'
        }.get(comment_order, '좋아요 많은 순')
        
        comments = data_extractor.get_video_comments(video_id, max_comments, order=comment_order)
        print(f"   수집된 댓글: {len(comments)}개 ({order_name})\n")
    
    # 3. AI 요약 생성 (1~2초)
    step_num = 3 if include_comments else 2
    print(f"🤖 {step_num}단계: 영상 내용 AI 요약 중...")
    summarizer = VideoSummarizer()
    
    try:
        summary = summarizer.generate_summary(
            transcript_data['full_text'],
            metadata=metadata,
            style=style
        )
        print(f"   ✅ 요약 완료! (압축률: {summary['compression_ratio']})\n")
        
    except Exception as e:
        return {
            'error': str(e),
            'transcript': transcript_data,
            'metadata': metadata,
        }
    
    # 4. 댓글 분석
    if include_comments and comments:
        step_num += 1
        print(f"💬 {step_num}단계: 댓글 AI 분석 중...")
        try:
            comment_analysis = summarizer.analyze_comments(comments, metadata)
            print(f"   ✅ 댓글 분석 완료!\n")
        except Exception as e:
            print(f"   ⚠️ 댓글 분석 실패: {e}\n")
            comment_analysis = None
    
    print(f"{'='*60}")
    print("✅ 전체 분석 완료!")
    print(f"{'='*60}\n")
    
    result = {
        'video_id': video_id,
        'language': transcript_data['language'],
        'duration': transcript_data['duration'],
        'word_count': transcript_data['word_count'],
        'summary': summary['summary'],
        'full_transcript': transcript_data['full_text'],
        'timestamped_transcript': transcript_data['timestamped_text'],
        'compression_ratio': summary['compression_ratio'],
    }
    
    if metadata:
        result['metadata'] = metadata
    
    if comments:
        result['comments'] = comments
        result['comment_count'] = len(comments)
    
    if comment_analysis:
        result['comment_analysis'] = comment_analysis
    
    return result


def get_key_moments_tool(video_url: str) -> Dict:
    """
    영상의 주요 순간 추출 (타임스탬프 포함)
    
    Args:
        video_url: YouTube 영상 URL
        
    Returns:
        주요 순간 리스트
    """
    print("⏱️ 주요 순간 추출 중...")
    
    extractor = TranscriptExtractor()
    summarizer = VideoSummarizer()
    
    try:
        # 자막을 5분 단위로 분할
        segments = extractor.get_transcript_segments(video_url, segment_duration=300)
        print(f"   영상을 {len(segments)}개 구간으로 분할\n")
        
        # 각 구간의 핵심 추출
        key_moments = summarizer.generate_key_moments(segments)
        
        return {
            'key_moments': key_moments,
            'total_segments': len(segments),
        }
        
    except Exception as e:
        return {'error': str(e)}


def ask_about_video_tool(video_url: str, question: str) -> str:
    """
    영상 내용에 대해 질문하기
    
    Args:
        video_url: YouTube 영상 URL
        question: 질문 내용
        
    Returns:
        답변 텍스트
    """
    print(f"❓ 질문: {question}\n")
    
    extractor = TranscriptExtractor()
    summarizer = VideoSummarizer()
    
    try:
        # 자막 추출
        transcript_data = extractor.get_transcript(video_url)
        
        # 질문 답변
        answer = summarizer.answer_question(
            transcript_data['full_text'],
            question
        )
        
        return answer
        
    except Exception as e:
        return f"오류: {str(e)}"


def save_summary_to_notion_tool(video_url: str) -> Dict:
    """
    YouTube 요약 분석을 Notion에 저장
    
    Args:
        video_url: YouTube 영상 URL
        
    Returns:
        Notion 저장 결과
    """
    print(f"\n{'='*60}")
    print("📝 요약 분석 Notion 저장")
    print(f"{'='*60}\n")
    
    # 분석 실행
    result = summarize_youtube_video_tool(video_url)
    
    if 'error' in result:
        return result
    
    # Notion 저장
    try:
        notion_result = save_analysis_to_notion(result)
        if notion_result.get('success'):
            print(f"✅ Notion 저장 완료!")
            print(f"   페이지: {notion_result.get('url')}\n")
            return {
                'success': True,
                'url': notion_result.get('url'),
                'message': '요약 분석이 Notion에 저장되었습니다.'
            }
        else:
            return notion_result
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'message': f'Notion 저장 실패: {str(e)}'
        }


# 프롬프트 로드
def load_instruction():
    """Agent instruction 프롬프트 파일 로드"""
    import os
    prompt_path = os.path.join(os.path.dirname(__file__), 'prompts', 'agent_instruction.txt')
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        # 폴백: 기본 instruction
        return "당신은 YouTube 영상 요약 전문가입니다."


# Google Agent Kit 에이전트 설정
root_agent = Agent(
    model='gemini-2.0-flash-exp',
    name='youtube_summary',
    description='YouTube 영상을 초고속으로 요약하는 AI 에이전트 (YouTube Summary with ChatGPT 스타일)',
    instruction=load_instruction(),
    tools=[
        summarize_youtube_video_tool,
        get_key_moments_tool,
        ask_about_video_tool,
        save_summary_to_notion_tool
    ],
)
