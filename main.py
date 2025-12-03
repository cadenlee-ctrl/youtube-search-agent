"""
Auto Video Agent - 메인 실행 스크립트

경제 뉴스 자동 영상 제작 및 YouTube 업로드
"""

import os
import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

from auto_video_agent import root_agent
from auto_video_agent.utils import config, get_logger

load_dotenv()

# Google Cloud 환경 변수 명시적 설정 (Google Gen AI SDK용)
if not os.getenv("GOOGLE_CLOUD_PROJECT"):
    os.environ["GOOGLE_CLOUD_PROJECT"] = "gemini-api2-471703"
if not os.getenv("GOOGLE_CLOUD_REGION"):
    os.environ["GOOGLE_CLOUD_REGION"] = "us-central1"

logger = get_logger(__name__)


async def run_auto_video_pipeline():
    """
    자동 영상 제작 파이프라인 실행
    
    Root Orchestrator Agent가 4개 SubAgent를 순차적으로 실행:
    1. News Collector Agent: 뉴스 수집 및 검증
    2. Content Creator Agent: 스크립트 생성, TTS, 이미지 수집
    3. Video Producer Agent: 영상 편집
    4. Publisher Agent: YouTube 업로드, Notion 기록
    """
    
    logger.info("=" * 60)
    logger.info("🚀 Auto Video Agent 시작 (Sequential Agent)")
    logger.info("=" * 60)
    
    # Config 검증
    if not config.validate():
        logger.error("❌ API 키 설정이 필요합니다. .env 파일을 확인하세요.")
        return
    
    try:
        # ADK Runner 설정
        session_service = InMemorySessionService()
        await session_service.create_session(
            app_name="auto_video_agent",
            user_id="auto_user",
            session_id="auto_session"
        )
        
        runner = Runner(
            app_name="auto_video_agent",
            agent=root_agent,
            session_service=session_service
        )
        
        logger.info("\n📋 Sequential Agent가 자동으로 작업을 실행합니다...\n")
        
        # 초기 프롬프트 - Sequential Agent 시작 명령
        user_message = """최신 비즈니스 뉴스로 자동 영상을 제작하고 YouTube에 업로드하세요.

파라미터:
- 뉴스 카테고리: 경제 (business)
- 뉴스 개수: 1개
- 영상 길이: 90초
- YouTube 공개 설정: private

모든 Agent를 순차 실행하여 최종 YouTube URL을 반환하세요."""
        
        # Agent 실행 - run_async()로 자동 완료
        logger.info("🔄 작업 실행 중...\n")
        
        final_response = ""
        async for event in runner.run_async(
            user_id="auto_user",
            session_id="auto_session",
            new_message=genai_types.Content(
                role="user",
                parts=[genai_types.Part.from_text(text=user_message)]
            ),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                final_response = event.content.parts[0].text
                logger.info(f"📝 {final_response}")
        
        logger.info("\n" + "=" * 60)
        logger.info("🎉 Auto Video Agent 완료!")
        logger.info("=" * 60)
        logger.info(f"\n최종 결과:\n{final_response}")
        logger.info("=" * 60)
        
        return {
            'success': True,
            'response': final_response
        }
        
    except Exception as e:
        logger.error(f"❌ 파이프라인 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    result = asyncio.run(run_auto_video_pipeline())
    
    if result:
        print("\n✅ 모든 작업이 성공적으로 완료되었습니다!")
    else:
        print("\n❌ 작업 중 오류가 발생했습니다. 로그를 확인하세요.")
