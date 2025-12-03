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
    layout="centered"
)

# CSS 스타일
st.markdown("""
<style>
    .main {
        max-width: 900px;
        margin: 0 auto;
        padding: 1rem;
    }
    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0.3rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2.5rem;
        font-size: 1rem;
    }
    .input-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .stTextInput>div>div>input {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        padding: 0.75rem;
        font-size: 1rem;
    }
    .stTextInput>div>div>input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 700;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        border: none;
        font-size: 1.1rem;
        margin-top: 1rem;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
    }
    .result-container {
        margin-top: 2.5rem;
        animation: fadeIn 0.5s ease-in;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .result-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px 12px 0 0;
        font-size: 1.4rem;
        font-weight: 700;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
    }
    .result-content {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-top: none;
        padding: 2rem;
        border-radius: 0 0 12px 12px;
        line-height: 1.9;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }
    .video-meta {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        border-left: 5px solid #667eea;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .meta-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #1f1f1f;
        margin-bottom: 1rem;
    }
    .meta-row {
        display: flex;
        justify-content: space-between;
        margin: 0.6rem 0;
        padding: 0.4rem 0;
        border-bottom: 1px solid #dee2e6;
    }
    .meta-label {
        font-weight: 600;
        color: #495057;
        font-size: 0.95rem;
    }
    .meta-value {
        color: #667eea;
        font-weight: 600;
        font-size: 0.95rem;
    }
    .section-title {
        font-size: 1.35rem;
        font-weight: 700;
        color: #1f1f1f;
        margin-top: 2rem;
        margin-bottom: 1rem;
        padding-bottom: 0.6rem;
        border-bottom: 3px solid #667eea;
        position: relative;
    }
    .section-title:before {
        content: '';
        position: absolute;
        bottom: -3px;
        left: 0;
        width: 60px;
        height: 3px;
        background: #764ba2;
    }
    .content-block {
        background: #f8f9fa;
        padding: 1.2rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .bullet-point {
        margin: 0.6rem 0;
        padding-left: 1.5rem;
        position: relative;
    }
    .bullet-point:before {
        content: '▸';
        position: absolute;
        left: 0;
        color: #667eea;
        font-weight: bold;
    }
    .notion-link {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem;
        border-radius: 10px;
        margin-top: 2rem;
        text-align: center;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    .notion-link a {
        color: white;
        text-decoration: none;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }
    .notion-link a:hover {
        opacity: 0.9;
    }
    .summary-box {
        background: #fff;
        border: 2px solid #667eea;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1.5rem 0;
    }
    .highlight {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# 헤더
st.markdown('<h1 class="main-header">YouTube Analysis Agent</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI 기반 유튜브 영상 분석 및 전략 도출</p>', unsafe_allow_html=True)

# URL 입력
video_url = st.text_input(
    "YouTube 영상 URL",
    placeholder="https://www.youtube.com/watch?v=...",
    label_visibility="visible"
)

# 분석 옵션
analysis_type = st.radio(
    "분석 유형",
    ["기본 분석", "전략 분석"],
    help="기본 분석: 요약 + 댓글 | 전략 분석: 기본 분석 + 마케팅 전략",
    horizontal=True
)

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
                st.success("✅ 분석이 완료되었습니다")
                
                st.markdown('<div class="result-container">', unsafe_allow_html=True)
                st.markdown('<div class="result-header">📊 분석 결과</div>', unsafe_allow_html=True)
                st.markdown('<div class="result-content">', unsafe_allow_html=True)
                
                # 이벤트에서 텍스트 및 메타데이터 추출
                full_text = ""
                notion_url = None
                video_metadata = {}
                
                for event in events:
                    try:
                        if event.content is not None:
                            if hasattr(event.content, 'parts') and event.content.parts:
                                for part in event.content.parts:
                                    if hasattr(part, 'text') and part.text:
                                        text = part.text
                                        full_text += text + "\n\n"
                                        
                                        # Notion URL 추출
                                        if "notion.so" in text:
                                            lines = text.split('\n')
                                            for line in lines:
                                                if "https://www.notion.so" in line:
                                                    # URL만 추출
                                                    import re
                                                    url_match = re.search(r'https://www\.notion\.so/[^\s\)]+', line)
                                                    if url_match:
                                                        notion_url = url_match.group(0)
                                        
                                        # 메타데이터 추출
                                        if "제목:" in text or "조회수:" in text:
                                            lines = text.split('\n')
                                            for line in lines:
                                                if line.strip().startswith('제목:'):
                                                    video_metadata['title'] = line.replace('제목:', '').strip()
                                                elif line.strip().startswith('조회수:'):
                                                    video_metadata['views'] = line.replace('조회수:', '').strip()
                                                elif line.strip().startswith('좋아요:'):
                                                    video_metadata['likes'] = line.replace('좋아요:', '').strip()
                                                elif line.strip().startswith('댓글:') or '댓글' in line and '개' in line:
                                                    video_metadata['comments'] = line.replace('댓글:', '').strip()
                    except Exception:
                        continue
                
                # 영상 메타데이터 표시
                if video_metadata:
                    st.markdown('<div class="video-meta">', unsafe_allow_html=True)
                    if 'title' in video_metadata:
                        st.markdown(f'<div class="meta-title">🎬 {video_metadata["title"]}</div>', unsafe_allow_html=True)
                    
                    meta_html = ""
                    if 'views' in video_metadata:
                        meta_html += f'<div class="meta-row"><span class="meta-label">👁️ 조회수</span><span class="meta-value">{video_metadata["views"]}</span></div>'
                    if 'likes' in video_metadata:
                        meta_html += f'<div class="meta-row"><span class="meta-label">👍 좋아요</span><span class="meta-value">{video_metadata["likes"]}</span></div>'
                    if 'comments' in video_metadata:
                        meta_html += f'<div class="meta-row"><span class="meta-label">💬 댓글</span><span class="meta-value">{video_metadata["comments"]}</span></div>'
                    
                    st.markdown(meta_html, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                
                # 결과 포맷팅
                if full_text:
                    sections = full_text.split('\n\n')
                    current_section = None
                    
                    for section in sections:
                        section = section.strip()
                        if not section:
                            continue
                        
                        # 메타데이터 섹션 제외
                        if any(x in section for x in ['제목:', '조회수:', '좋아요:', '언어:', '길이:', '단어 수:']):
                            continue
                        
                        # Notion URL 제외
                        if "notion.so" in section:
                            continue
                        
                        # 큰 제목 (##, ###으로 시작)
                        if section.startswith('##'):
                            title = section.replace('##', '').strip()
                            st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
                            current_section = title
                        
                        # 이모지 제목
                        elif any(section.startswith(emoji) for emoji in ['📝', '🎯', '💡', '🔍', '📊', '💭', '⭐', '🎬', '📈', '🚀']):
                            st.markdown(f'<div class="section-title">{section}</div>', unsafe_allow_html=True)
                        
                        # 리스트 항목 (-, *, •로 시작)
                        elif section.startswith(('-', '*', '•', '▸')):
                            lines = section.split('\n')
                            for line in lines:
                                if line.strip():
                                    clean_line = line.lstrip('-*•▸ ').strip()
                                    st.markdown(f'<div class="bullet-point">{clean_line}</div>', unsafe_allow_html=True)
                        
                        # 요약/핵심 내용 (특별 박스)
                        elif '요약' in section or '핵심' in section or '결론' in section:
                            st.markdown(f'<div class="summary-box">{section}</div>', unsafe_allow_html=True)
                        
                        # 일반 텍스트
                        else:
                            # 강조 표현 감지
                            if any(word in section for word in ['중요', '핵심', '포인트', '전략', '특징']):
                                st.markdown(f'<div class="content-block">{section}</div>', unsafe_allow_html=True)
                            else:
                                st.markdown(section)
                    
                    # Notion 링크 표시
                    if notion_url:
                        st.markdown(
                            f'<div class="notion-link"><a href="{notion_url}" target="_blank">🔗 Notion에서 자세히 보기</a></div>',
                            unsafe_allow_html=True
                        )
                else:
                    st.info("분석 결과를 표시할 수 없습니다.")
                
                st.markdown('</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"오류 발생: {str(e)}")

# 푸터
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 0.9rem;'>Powered by Google Agent Kit & Gemini AI</p>",
    unsafe_allow_html=True
)
