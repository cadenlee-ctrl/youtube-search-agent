"""
Publisher Agent

영상 배포 및 기록을 담당하는 Agent
"""

from pathlib import Path
from google.adk.agents.llm_agent import Agent
from auto_video_agent.tools.publish_tools import (
    generate_youtube_metadata,
    upload_to_youtube,
    save_to_notion
)

# 프롬프트 파일 로드
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_instruction():
    try:
        with open(PROMPTS_DIR / "publisher.txt", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return "당신은 영상 배포 전문가입니다."

# Publisher Agent 정의
publisher_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="publisher",
    description="영상 배포 및 기록 전문 Agent",
    instruction=load_instruction(),
    tools=[
        generate_youtube_metadata,
        upload_to_youtube,
        save_to_notion
    ],
)
