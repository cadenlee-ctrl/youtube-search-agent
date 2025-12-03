"""
Auto Video Agent - Streamlit UI
경제 뉴스 자동 영상 제작 웹 인터페이스
"""

import streamlit as st
import asyncio
import os
from datetime import datetime
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google import genai
from google.genai import types

# Agent import
from auto_video_agent.agent import video_creator_agent

# 페이지 설정
st.set_page_config(
    page_title="경제 뉴스 자동 영상 제작",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# CSS 스타일
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    .status-box {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .success-box {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .info-box {
        background: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 헤더
st.markdown("""
<div class="main-header">
    <h1>🎬 경제 뉴스 자동 영상 제작</h1>
    <p>AI가 경제 뉴스를 수집하고 영상을 만들어 유튜브에 업로드합니다</p>
</div>
""", unsafe_allow_html=True)

# 세션 상태 초기화
if "session_service" not in st.session_state:
    st.session_state.session_service = InMemorySessionService()
    st.session_state.session = st.session_state.session_service.create_session(
        app_name="auto_video_creator",
        user_id="streamlit_user"
    )
    st.session_state.runner = Runner(
        app_name="auto_video_creator",
        agent=video_creator_agent,
        session_service=st.session_state.session_service
    )

# 메인 UI
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### ⚙️ 설정")
    
    # 카테고리 선택
    category = st.selectbox(
        "뉴스 카테고리",
        ["경제", "주식", "부동산", "금융", "글로벌 경제"],
        index=0
    )
    
    # 음성 성별
    voice_gender = st.selectbox(
        "나레이션 음성",
        ["FEMALE (여성)", "MALE (남성)"],
        index=0
    ).split()[0]

with col2:
    st.markdown("### 📊 통계")
    st.metric("제작 대기", "1개")
    st.metric("예상 소요 시간", "3~5분")

# 실행 버튼
st.markdown("---")

if st.button("🎬 영상 제작 시작", type="primary", use_container_width=True):
    
    # 진행 상황 표시
    progress_placeholder = st.empty()
    log_placeholder = st.empty()
    
    progress_placeholder.markdown("""
    <div class="status-box">
        <h4>⏳ 영상 제작 중...</h4>
        <p>전체 프로세스는 3~5분 정도 소요됩니다.</p>
    </div>
    """, unsafe_allow_html=True)
    
    logs = []
    
    async def run_agent():
        """Agent 비동기 실행"""
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] 🚀 Agent 시작")
        log_placeholder.text("\n".join(logs))
        
        # Agent 실행
        query = f"{category} 뉴스로 영상 1개 제작해주세요. 음성은 {voice_gender} 목소리로 설정해주세요."
        
        async for event in st.session_state.runner.run_async(
            session_id=st.session_state.session.id,
            user_id="streamlit_user",
            new_message=types.Content(
                role="user",
                parts=[types.Part(text=query)]
            )
        ):
            # 이벤트 로깅
            if hasattr(event, 'tool_call'):
                tool_name = event.tool_call.name if hasattr(event.tool_call, 'name') else "Unknown"
                logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] 🔧 Tool 실행: {tool_name}")
                log_placeholder.text("\n".join(logs[-10:]))  # 최근 10개만 표시
            
            if event.turn_complete:
                logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ 완료!")
                log_placeholder.text("\n".join(logs[-10:]))
                
                # 최종 결과
                response_text = event.response.text if hasattr(event.response, 'text') else str(event.response)
                
                progress_placeholder.markdown(f"""
                <div class="success-box">
                    <h4>🎉 영상 제작 완료!</h4>
                    <p>{response_text}</p>
                </div>
                """, unsafe_allow_html=True)
                
                return response_text
        
        return "프로세스 완료"
    
    # 비동기 실행
    try:
        result = asyncio.run(run_agent())
        
        # 결과 표시
        st.markdown("---")
        st.markdown("### 📋 최종 결과")
        
        # 출력 폴더 확인
        output_dir = os.path.join(os.getcwd(), "output")
        if os.path.exists(output_dir):
            files = os.listdir(output_dir)
            videos = [f for f in files if f.endswith('.mp4')]
            
            if videos:
                latest_video = sorted(videos, reverse=True)[0]
                video_path = os.path.join(output_dir, latest_video)
                
                st.markdown(f"""
                <div class="info-box">
                    <h4>📹 생성된 영상</h4>
                    <p><strong>파일:</strong> {latest_video}</p>
                    <p><strong>경로:</strong> <code>{video_path}</code></p>
                </div>
                """, unsafe_allow_html=True)
                
                # 영상 다운로드
                with open(video_path, "rb") as file:
                    st.download_button(
                        label="📥 영상 다운로드",
                        data=file,
                        file_name=latest_video,
                        mime="video/mp4",
                        use_container_width=True
                    )
        
        st.balloons()
        
    except Exception as e:
        st.error(f"❌ 오류 발생: {e}")
        st.exception(e)

# 사이드바 정보
with st.sidebar:
    st.markdown("### ℹ️ 정보")
    st.markdown("""
    **필요한 API 키:**
    - `GOOGLE_API_KEY` (Gemini)
    - `NEWSAPI_KEY` (뉴스 수집)
    - `UNSPLASH_ACCESS_KEY` (이미지)
    - `NOTION_TOKEN` (기록)
    
    **선택 사항:**
    - Google Cloud TTS 인증
    - YouTube OAuth 설정
    """)
    
    st.markdown("---")
    st.markdown("### 📂 출력 폴더")
    output_dir = os.path.join(os.getcwd(), "output")
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        st.write(f"파일 {len(files)}개")
    else:
        st.write("없음")

# 하단 정보
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.9rem;'>
    Made with ❤️ using Google ADK & Streamlit<br>
    © 2025 Auto Video Agent
</div>
""", unsafe_allow_html=True)
