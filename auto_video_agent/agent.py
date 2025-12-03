"""
Auto Video Agent - Root Sequential Agent
Google ADK를 사용한 경제 뉴스 영상 자동 제작 Multi-Agent
"""

import os
from pathlib import Path
from google.adk.agents.sequential_agent import SequentialAgent

# SubAgent들 import
from .agents.news_collector_agent import news_collector_agent
from .agents.content_creator_agent import content_creator_agent
from .agents.video_producer_agent import video_producer_agent
from .agents.publisher_agent import publisher_agent

# 시스템 프롬프트 로드
PROMPTS_DIR = Path(__file__).parent / "prompts"

def load_instruction():
    """Root Agent instruction 로드"""
    try:
        with open(PROMPTS_DIR / "orchestrator.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return """당신은 경제 뉴스 영상 자동 제작 Sequential Agent입니다.

**자동 실행 모드: 사용자 입력 없이 모든 Agent를 순차적으로 실행합니다.**

4개의 Agent가 순서대로 자동 실행됩니다:
1. News Collector → 2. Content Creator → 3. Video Producer → 4. Publisher

각 Agent의 출력이 다음 Agent의 입력으로 자동 전달됩니다.
최종 결과(YouTube URL)를 반환할 때까지 중단 없이 실행합니다."""


# Root Sequential Agent 정의
root_agent = SequentialAgent(    
    name='auto_video_sequential',
    description='경제 뉴스 자동 영상 제작 Sequential Agent',    
    sub_agents=[
        news_collector_agent,
        content_creator_agent,
        video_producer_agent,
        publisher_agent
    ],
)


if __name__ == "__main__":
    print("📺 Auto Video Sequential Agent 초기화 완료")
    print(f"   Model: gemini-2.0-flash-exp")
    print(f"   Agents: 4개 (순차 실행)")
    print(f"   - News Collector")
    print(f"   - Content Creator")
    print(f"   - Video Producer")
    print(f"   - Publisher")
