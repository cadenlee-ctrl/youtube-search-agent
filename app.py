"""
YouTube Analysis Agent - Web Interface
Streamlit 기반 사용자 인터페이스
"""

import streamlit as st
import os
import asyncio
from dotenv import load_dotenv

# Agent 임포트
from summary_agent.agent import root_agent as summary_agent
from strategy_agent.agent import root_agent as strategy_agent

# ADK Runtime 임포트
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# 환경변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="YouTube Analysis Agent",
    page_icon="🎥",
    layout="wide"
)

# CSS 스타일
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
        color: #1f1f1f;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF0000;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.6rem 1rem;
        border: none;
        font-size: 1rem;
    }
    .stButton>button:hover {
        background-color: #CC0000;
    }
    .result-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid #FF0000;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 헤더
st.markdown('<h1 class="main-header">YouTube Analysis Agent</h1>', unsafe_allow_html=True)
st.markdown("AI 기반 유튜브 영상 분석 및 전략 도출")
st.markdown("---")

# URL 입력
video_url = st.text_input(
    "YouTube 영상 URL",
    placeholder="https://www.youtube.com/watch?v=...",
    label_visibility="collapsed"
)

# 분석 옵션
col1, col2 = st.columns(2)

with col1:
    analysis_type = st.radio(
        "분석 유형",
        ["기본 분석", "전략 분석"],
        help="기본 분석: 요약 + 댓글 | 전략 분석: 기본 분석 + 마케팅 전략",
        horizontal=True
    )

with col2:
    include_comments = st.checkbox("댓글 분석 포함", value=True)

# 분석 시작
if st.button("분석 시작", type="primary", use_container_width=True):
    if not video_url:
        st.error("YouTube URL을 입력해주세요")
    else:
        with st.spinner("분석 중..."):
            try:
                # 기본 분석 (Summary Agent)
                if analysis_type == "기본 분석":
                    user_query = f"""다음 YouTube 영상을 분석해주세요:
URL: {video_url}
요약 스타일: detailed
댓글 분석: {'포함' if include_comments else '제외'}
최대 댓글 수: 100
댓글 정렬: likes

summarize_youtube_video_tool을 사용하고, 결과를 Notion에 저장하세요."""
                    
                    async def run_summary():
                        session_service = InMemorySessionService()
                        session = await session_service.create_session(
                            app_name="youtube_summary_agent",
                            user_id="streamlit_user"
                        )
                        
                        runner = Runner(
                            app_name="youtube_summary_agent",
                            agent=summary_agent,
                            session_service=session_service
                        )
                        
                        events = []
                        async for event in runner.run_async(
                            session_id=session.id,
                            user_id="streamlit_user",
                            new_message=types.Content(
                                role="user",
                                parts=[types.Part(text=user_query)]
                            )
                        ):
                            events.append(event)
                        return events
                    
                    events = asyncio.run(run_summary())
                
                # 전략 분석 (Strategy Agent)
                else:
                    user_query = f"""다음 YouTube 영상의 마케팅 전략을 분석해주세요:
URL: {video_url}

analyze_video_tool로 데이터를 수집한 후, 경쟁사 분석, 타겟 고객 분석, 콘텐츠 전략을 도출하고 Notion에 저장하세요."""
                    
                    async def run_strategy():
                        session_service = InMemorySessionService()
                        session = await session_service.create_session(
                            app_name="youtube_strategy_agent",
                            user_id="streamlit_user"
                        )
                        
                        runner = Runner(
                            app_name="youtube_strategy_agent",
                            agent=strategy_agent,
                            session_service=session_service
                        )
                        
                        events = []
                        async for event in runner.run_async(
                            session_id=session.id,
                            user_id="streamlit_user",
                            new_message=types.Content(
                                role="user",
                                parts=[types.Part(text=user_query)]
                            )
                        ):
                            events.append(event)
                        return events
                    
                    events = asyncio.run(run_strategy())
                
                # 결과 표시
                st.success("분석 완료")
                st.markdown("---")
                
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                st.subheader("분석 결과")
                
                for i, event in enumerate(events):
                    try:
                        if event.content is not None:
                            if hasattr(event.content, 'parts') and event.content.parts:
                                for part in event.content.parts:
                                    if hasattr(part, 'text') and part.text:
                                        st.markdown(part.text)
                    except Exception as e:
                        st.warning(f"이벤트 {i} 처리 오류: {str(e)}")
                        continue
                
                st.markdown('</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"오류 발생: {str(e)}")

# 푸터
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 0.9rem;'>Powered by Google Agent Kit & Gemini AI</p>",
    unsafe_allow_html=True
)
