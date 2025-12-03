"""
Video Producer Agent

영상 편집 및 합성을 담당하는 전문가 Agent
"""

from pathlib import Path
from google.adk.agents.llm_agent import Agent
from auto_video_agent.tools.video_tools import (
    create_video,
    add_subtitles,
    add_effects
)

# 프롬프트 파일 로드
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_instruction():
    try:
        with open(PROMPTS_DIR / "video_producer.txt", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return "당신은 영상 편집 전문가입니다."

# Video Producer Agent 정의
video_producer_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="video_producer",
    description="영상 편집 및 합성 전문 Agent",
    instruction=load_instruction(),
    tools=[
        create_video,
        add_subtitles,
        add_effects
    ],
)
