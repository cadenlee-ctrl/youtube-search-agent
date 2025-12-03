# Auto Video Agent 🎬

**Google ADK 기반 경제 뉴스 영상 자동 제작 에이전트**

## 🎯 주요 기능

1. **뉴스 수집** - NewsAPI.org로 최신 경제 뉴스 자동 수집
2. **스크립트 생성** - Gemini로 영상 스크립트 작성
3. **음성 합성** - Google Cloud TTS로 내레이션 생성
4. **영상 제작** - MoviePy로 이미지+음성 영상 조합
5. **유튜브 업로드** - YouTube Data API v3로 자동 업로드
6. **Notion 로깅** - 제작 이력 자동 기록

---

## 📁 프로젝트 구조

```
youtube-search-agent/
├── auto_video_agent/
│   ├── agent.py                 # Root Orchestrator Agent
│   ├── __init__.py
│   ├── agents/                  # SubAgents
│   │   ├── news_collector_agent.py
│   │   ├── content_creator_agent.py
│   │   ├── video_producer_agent.py
│   │   └── publisher_agent.py
│   ├── tools/                   # 순수 Python 함수
│   │   ├── news_tools.py
│   │   ├── content_tools.py
│   │   ├── video_tools.py
│   │   └── publish_tools.py
│   ├── prompts/                 # 각 Agent 프롬프트
│   └── utils/
│       ├── config.py
│       └── logger.py
├── main.py                      # ADK Runner 실행
├── .env
└── output/                      # 생성된 영상/음성
```

---

## 🏗️ 아키텍처 (ADK Orchestrator Pattern)

```
Root Orchestrator Agent (root_agent)
├── SubAgent: News Collector
│   ├── Tool: collect_trending_economic_news()
│   └── Tool: validate_news_content()
├── SubAgent: Content Creator
│   ├── Tool: generate_video_script()
│   ├── Tool: generate_voice()
│   └── Tool: fetch_stock_images()
├── SubAgent: Video Producer
│   ├── Tool: create_video()
│   ├── Tool: add_subtitles()
│   └── Tool: add_effects()
└── SubAgent: Publisher
    ├── Tool: generate_youtube_metadata()
    ├── Tool: upload_to_youtube()
    └── Tool: save_to_notion()
```

**핵심 설계:**
- Root Agent는 `sub_agents=[]`로 SubAgent 관리 (tools 없음)
- 각 SubAgent는 `tools=[func1, func2, ...]` 보유
- Tools는 순수 Python 함수 (FunctionDeclaration 사용 안 함)
- `google.adk.agents.llm_agent.Agent` 사용
- `google.adk.runners.Runner`로 실행

---

## 🚀 Quick Start

### 1. 환경 설정

```bash
# .env 파일 생성
cp .env.example .env

# API Keys 입력
# - GOOGLE_API_KEY (Gemini)
# - NEWS_API_KEY (NewsAPI.org)
# - GOOGLE_CLOUD_TTS_KEY (GCP)
# - UNSPLASH_ACCESS_KEY (이미지)
# - YOUTUBE_CLIENT_ID/SECRET (유튜브)
# - NOTION_TOKEN/DATABASE_ID (Notion)
```

### 2. 의존성 설치

```bash
pip install google-adk requests python-dotenv moviepy google-cloud-texttospeech google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 3. 실행

```bash
python main.py
```

입력 예시:
```
You: 오늘 경제 뉴스로 유튜브 영상 만들어줘
```

---

## 🔧 주요 컴포넌트

### Root Orchestrator (`auto_video_agent/agent.py`)
```python
from google.adk.agents.llm_agent import Agent

root_agent = Agent(
    model="gemini-2.0-flash-exp",
    system_prompt=...,
    sub_agents=[
        news_collector_agent,
        content_creator_agent,
        video_producer_agent,
        publisher_agent
    ]
)
```

### SubAgent 예시 (`agents/news_collector_agent.py`)
```python
from google.adk.agents.llm_agent import Agent
from auto_video_agent.tools.news_tools import (
    collect_trending_economic_news,
    validate_news_content
)

news_collector_agent = Agent(
    model="gemini-2.0-flash-exp",
    system_prompt=...,
    tools=[
        collect_trending_economic_news,
        validate_news_content
    ]
)
```

### Tool 예시 (`tools/news_tools.py`)
```python
def collect_trending_economic_news(category: str = "경제", limit: int = 1) -> Dict:
    """순수 Python 함수 - Dict 반환"""
    # NewsAPI 호출
    return {"articles": [...]}
```

### Runner (`main.py`)
```python
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from auto_video_agent import root_agent

session_service = InMemorySessionService()
runner = Runner(agent=root_agent, session_service=session_service)

response = runner.run("오늘 경제 뉴스로 영상 만들어줘")
```

---

## 📊 워크플로우

```
1. 사용자 요청
   ↓
2. Root Agent → News Collector SubAgent
   - collect_trending_economic_news() 실행
   - validate_news_content() 검증
   ↓
3. Root Agent → Content Creator SubAgent
   - generate_video_script(뉴스) → 스크립트
   - generate_voice(스크립트) → TTS 음성
   - fetch_stock_images(키워드) → 이미지
   ↓
4. Root Agent → Video Producer SubAgent
   - create_video(음성, 이미지) → MP4
   - add_subtitles(영상, 스크립트) → 자막
   - add_effects(영상) → 효과
   ↓
5. Root Agent → Publisher SubAgent
   - generate_youtube_metadata(제목, 키워드)
   - upload_to_youtube(영상, 메타데이터)
   - save_to_notion(제작 이력)
   ↓
6. 완료 메시지 반환
```

---

## 🛠️ 커스터마이징

### 뉴스 소스 변경
`tools/news_tools.py`에서 NewsAPI 파라미터 수정:
```python
params = {
    "country": "kr",           # 국가 변경
    "category": "business",    # 카테고리 변경
    "pageSize": limit
}
```

### 영상 스타일 변경
`agents/content_creator_agent.py` 프롬프트 수정:
```python
system_prompt = """
영상 스타일: 밝고 경쾌한 톤
대상 연령: 20-30대
길이: 90초 (조정 가능)
"""
```

### 유튜브 설정
`tools/publish_tools.py`에서 기본 privacy 변경:
```python
def upload_to_youtube(..., privacy: str = "private"):  # unlisted, public
```

---

## 🔑 API 키 발급

1. **Google API Key**: [Google AI Studio](https://aistudio.google.com/app/apikey)
2. **NewsAPI**: [NewsAPI.org](https://newsapi.org/register)
3. **Google Cloud TTS**: [GCP Console](https://console.cloud.google.com/)
4. **Unsplash**: [Unsplash Developers](https://unsplash.com/developers)
5. **YouTube API**: [Google Cloud Console](https://console.cloud.google.com/) → APIs & Services
6. **Notion**: [Notion Integrations](https://www.notion.so/my-integrations)

---

## 🧪 테스트

```bash
# 단순 실행 테스트
python main.py

# 입력: "경제 뉴스로 유튜브 쇼츠 만들어줘"
```

예상 출력:
```
📰 뉴스 수집 중...
✅ 3개 뉴스 수집 완료
✍️ 스크립트 생성 중...
🎤 TTS 음성 생성 중...
🎬 영상 생성 중...
📤 유튜브 업로드 중...
✅ 완료! 영상 URL: https://youtube.com/watch?v=...
```

---

## 🐛 트러블슈팅

### ModuleNotFoundError: google.adk
```bash
pip install google-adk
```

### ImportError: Agent
- **잘못된 임포트**: `from google.genai import Agent` ❌
- **올바른 임포트**: `from google.adk.agents.llm_agent import Agent` ✅

### API 인증 오류
- `.env` 파일에 API 키 확인
- 환경변수 로드: `from dotenv import load_dotenv; load_dotenv()`

---

## 📝 참고 자료

- [Google ADK 문서](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-development-kit)
- [Gemini API 가이드](https://ai.google.dev/gemini-api/docs)
- [ADK 샘플 코드](https://github.com/google/adk-examples)

---

## 📄 라이선스

MIT License

---

## 👤 Author

자동 영상 제작 시스템 v1.0
