"""
Content Creator Agent

뉴스를 영상 콘텐츠로 변환하는 크리에이터 Agent
"""

from pathlib import Path
from google.adk.agents.llm_agent import Agent
from auto_video_agent.tools.content_tools import (
    generate_video_script,
    generate_voice,
    fetch_stock_images
)

# 프롬프트 파일 로드
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_instruction():
    try:
        with open(PROMPTS_DIR / "content_creator.txt", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return "당신은 영상 콘텐츠 제작 전문가입니다."

# Content Creator Agent 정의
content_creator_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="content_creator",
    description="뉴스 콘텐츠 제작 전문 Agent",
    instruction=load_instruction(),
    tools=[
        generate_video_script,
        generate_voice,
        fetch_stock_images
    ],
)
