"""
News Collector Agent

경제 뉴스를 수집하고 검증하는 전문 Agent
"""

import os
from pathlib import Path
from google.adk.agents.llm_agent import Agent
from auto_video_agent.tools.news_tools import (
    collect_trending_economic_news,
    validate_news_content
)

# 프롬프트 파일 로드
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_instruction():
    try:
        with open(PROMPTS_DIR / "news_collector.txt", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return """당신은 경제 뉴스 수집 전문가입니다.

**중요: 사용자에게 파라미터를 묻지 말고 즉시 실행하세요.**

기본 파라미터:
- category="경제" (고정)
- limit=1 (고정)

즉시 collect_trending_economic_news(category="경제", limit=1)을 호출하고,
반환된 뉴스 데이터를 상위 Agent에게 전달하세요.

질문하지 말고 바로 실행하세요."""

# News Collector Agent 정의
news_collector_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="news_collector",
    description="경제 뉴스 수집 및 검증 전문 Agent",
    instruction=load_instruction(),
    tools=[
        collect_trending_economic_news,
        validate_news_content
    ],
)
