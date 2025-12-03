"""
YouTube Strategy Agent
채널 성장 및 콘텐츠 전략 전문가 Agent
"""

import os
from dotenv import load_dotenv
from typing import Dict
from google.adk.agents.llm_agent import Agent

# summary_agent의 분석 도구 임포트
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from summary_agent.agent import summarize_youtube_video_tool

# 환경변수 로드
load_dotenv()


def analyze_video_tool(video_url: str) -> Dict:
    """
    YouTube 영상 전략 분석 (데이터 수집만, Notion 저장 안함)
    
    경쟁사 분석, 트렌드 파악, 벤치마킹을 위해 영상 데이터를 수집합니다.
    Agent가 이 데이터로 전략 분석을 수행합니다.
    
    Args:
        video_url: 분석할 YouTube 영상 URL
        
    Returns:
        영상 분석 결과 (요약, 댓글 분석, 시청자 반응)
    """
    print(f"\n{'='*60}")
    print("📊 전략 분석용 데이터 수집")
    print(f"{'='*60}\n")
    
    # summary_agent의 분석 도구 활용 (Notion 저장 안함)
    result = summarize_youtube_video_tool(
        video_url=video_url,
        style='detailed',
        include_comments=True,
        max_comments=100,
        comment_order='likes'
    )
    
    # 전략 분석을 위한 핵심 정보만 추출
    if 'error' in result:
        return result
    
    strategy_data = {
        'video_id': result.get('video_id'),
        'video_url': video_url,
        'metadata': result.get('metadata', {}),
        'summary': result.get('summary'),
        'comment_analysis': result.get('comment_analysis'),
        'comment_count': result.get('comment_count', 0),
        'duration': result.get('duration'),
        'language': result.get('language'),
    }
    
    print(f"✅ 데이터 수집 완료")
    print(f"   이제 Agent가 전략 분석을 수행합니다...\n")
    return strategy_data


def analyze_and_save_strategy_tool(video_url: str) -> Dict:
    """
    YouTube 영상 전략 분석 + Notion 자동 저장
    
    1. 영상 데이터 수집
    2. Agent가 전략 분석 수행 (gemini-3-pro-preview)
    3. 전략 분석 결과를 Notion에 자동 저장
    
    Args:
        video_url: 분석할 YouTube 영상 URL
        
    Returns:
        전략 분석 결과 + Notion 저장 URL
    """
    from .notion_strategy_saver import save_strategy_to_notion
    
    print(f"\n{'='*60}")
    print("🎯 전략 분석 + Notion 저장 시작")
    print(f"{'='*60}\n")
    
    # 1. 데이터 수집
    video_data = analyze_video_tool(video_url)
    
    if 'error' in video_data:
        return video_data
    
    # 2. Agent가 자동으로 전략 분석 수행
    # (이 함수는 데이터만 제공, Agent의 LLM이 전략 분석)
    
    # 참고: Agent의 응답을 받으려면 이 도구 호출 후 
    # Agent가 자연어로 전략 분석 결과를 제공합니다.
    # 그 결과를 save_strategy_to_notion_tool로 저장해야 합니다.
    
    return {
        **video_data,
        'message': '데이터 수집 완료. Agent가 전략 분석을 수행합니다.',
        'next_action': 'Agent 응답 후 save_strategy_to_notion_tool 호출 필요'
    }


def save_strategy_to_notion_tool(video_url: str, strategy_analysis: str) -> Dict:
    """
    전략 분석 결과를 Notion에 저장
    
    Args:
        video_url: 분석한 YouTube 영상 URL
        strategy_analysis: Agent가 생성한 전략 분석 텍스트
        
    Returns:
        Notion 저장 결과
    """
    from .notion_strategy_saver import save_strategy_to_notion
    
    print(f"\n{'='*60}")
    print("💾 전략 분석 Notion 저장")
    print(f"{'='*60}\n")
    
    # 영상 데이터 수집 (이미 analyze_video_tool로 수집했지만, 데이터 전달이 어려우므로 캐싱 활용)
    print("📊 영상 데이터 수집 중...")
    video_data = analyze_video_tool(video_url)
    
    if 'error' in video_data:
        return video_data
    
    # Notion 저장
    result = save_strategy_to_notion(video_data, strategy_analysis)
    
    return result


# 프롬프트 로드
def load_instruction():
    """Strategy Agent instruction 프롬프트 파일 로드"""
    prompt_path = os.path.join(os.path.dirname(__file__), 'prompts', 'strategy_instruction.txt')
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "당신은 YouTube 콘텐츠 전략 전문가입니다."


# YouTube Strategy Agent 설정
root_agent = Agent(
    model='gemini-3-pro-preview',  # 최신 Gemini 3 Pro - 전략적 판단 및 사고(Thinking) 기능
    name='youtube_strategy',
    description='YouTube 채널 성장 및 콘텐츠 전략 전문가 - 10년 경력의 콘텐츠 마케팅 및 데이터 분석 전문가',
    instruction=load_instruction(),
    tools=[
        analyze_video_tool,
        analyze_and_save_strategy_tool,
        save_strategy_to_notion_tool
    ],
)
