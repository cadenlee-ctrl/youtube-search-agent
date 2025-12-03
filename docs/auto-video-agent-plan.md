# 🎬 자동 경제 뉴스 영상 제작 Agent 기획서

**프로젝트명**: Auto Economic News Video Agent  
**작성일**: 2025년 12월 2일  
**버전**: 1.0  

---

## 📌 프로젝트 개요

### 목표
인기 경제 뉴스를 자동으로 수집하여 AI 아바타 영상으로 제작하고, 유튜브에 자동 업로드하는 완전 자동화 시스템 구축

### 핵심 가치
- ⏰ **완전 자동화**: 사람 개입 없이 하루 3번 자동 실행
- 📰 **트렌드 기반**: 조회수 높은 경제 뉴스 자동 선별
- 🎯 **가치 제공**: 유용한 경제 정보를 영상으로 재가공

---

## 🎯 주요 기능

### Phase 1: MVP (최소 기능 제품) - 우선 구현
1. ✅ 경제 뉴스 수집 (조회수 기반)
2. ✅ AI 스크립트 생성 및 편집
3. ✅ TTS 음성 생성
4. ✅ 무료 스톡 이미지 자동 삽입
5. ✅ 영상 합성 (MoviePy)
6. ✅ 유튜브 자동 업로드 (메타데이터 포함)
7. ✅ Notion 자동 기록
8. ✅ **CLI 실행** (UI 없음, 완전 자동)

### Phase 2: 자동화 및 고도화
- 🔄 **Windows 스케줄러 통합** (하루 3번 자동 실행)
- 🎨 AI 아바타 추가 (D-ID API)
- 📊 성과 분석 및 최적화
- 🖼️ 썸네일 자동 생성

### 실행 방식
**완전 자동 (No UI)**
- `python auto_video_agent/main.py` 실행 → 모든 과정 자동 진행
- 또는 `run_auto_video.bat` 더블클릭
- Windows 작업 스케줄러로 정해진 시간에 자동 실행
- 진행 상황은 콘솔 로그로 확인

---

## 🏗️ 시스템 아키텍처

### 실행 흐름 (완전 자동)

```
[스케줄러/수동 실행]
    ↓
[Agent 시작] → 사용자 입력 없음, 자동 진행
    ↓
[Tool 1~8 순차 실행]
    ↓
[완료 후 종료]
```

### 워크플로우 (Multi-Agent 아키텍처) ⭐

```mermaid
graph TD
    A[main.py 실행] --> B[Orchestrator Agent 시작]
    
    B --> C[News Collector Agent]
    C --> C1[뉴스 수집 Tool]
    C1 --> C2[뉴스 선별 & 검증]
    
    C2 --> D[Content Creator Agent]
    D --> D1[스크립트 생성 Tool]
    D1 --> D2[TTS 음성 생성 Tool]
    D2 --> D3[이미지 수집 Tool]
    
    D3 --> E[Video Producer Agent]
    E --> E1[영상 합성 Tool]
    E1 --> E2[자막/효과 추가 Tool]
    
    E2 --> F[Publisher Agent]
    F --> F1[메타데이터 생성 Tool]
    F1 --> F2[YouTube 업로드 Tool]
    F2 --> F3[Notion 기록 Tool]
    
    F3 --> G[완료 - 프로세스 종료]
    
    style A fill:#e1f5ff
    style B fill:#fff9c4
    style C fill:#c8e6c9
    style D fill:#bbdefb
    style E fill:#f8bbd0
    style F fill:#d1c4e9
    style G fill:#c8e6c9
```

**핵심 개선점**:
- ✅ **책임 분리**: 각 Agent가 명확한 역할 담당
- ✅ **재사용성**: 각 Agent를 독립적으로 테스트/개선 가능
- ✅ **확장성**: 새로운 Agent 추가 용이
- ✅ **오류 격리**: 한 Agent 실패가 전체에 영향 최소화

### 데이터 플로우 (자동 전달)

```
[경제 뉴스 API] 
    ↓ (뉴스 데이터: title, content, url)
[Gemini AI - 스크립트 생성] 
    ↓ (편집된 스크립트: intro, main, outro, keywords)
[Google Cloud TTS] 
    ↓ (음성 파일: output/audio_xxx.mp3)
[Unsplash API] 
    ↓ (이미지 5장: output/images/xxx.jpg)
[MoviePy - 영상 합성] 
    ↓ (최종 영상: output/video_xxx.mp4)
[Gemini AI - 메타데이터 생성]
    ↓ (title, description, tags)
[YouTube Upload API] 
    ↓ (업로드 완료: video_id, url)
[Notion API]
    ↓ (기록 완료)
[종료]
```

**모든 데이터는 Agent가 자동으로 Tool 간 전달 처리**

---

## 🔧 기술 스택

### 0. 프레임워크 (핵심) ⭐
- **Google Agent Development Kit (ADK)** 
- Agent 기반 워크플로우 오케스트레이션
- Tool 함수 자동 호출 및 체이닝
- 기존 summary_agent, strategy_agent와 동일한 패턴

### 1. 뉴스 수집
- **Google News API** 또는 **NewsAPI.org**
- 키워드: "경제", "주식", "부동산", "금융" 등
- 필터: 조회수, 최신순, 한국어

### 2. AI 스크립트 생성
- **Google Gemini AI** (gemini-2.0-flash-exp)
- 역할: 뉴스 → 친근한 설명 스타일로 재구성
- 길이: 1~2분 분량 (약 300~400자)
- **ADK Agent가 자동으로 Tool 호출 및 데이터 전달**
- **별도 함수 호출 불필요 - Agent instruction으로 제어**

### 3. TTS (Text-to-Speech)
**옵션 A: Google Cloud TTS** ✅ 추천
- 자연스러운 한국어 음성
- 다양한 목소리 선택 가능
- 가격: 100만 자까지 무료

**옵션 B: OpenAI TTS**
- 고품질 음성
- 가격: $15 / 1M characters

**옵션 C: ElevenLabs** (고품질)
- 매우 자연스러운 음성
- 무료 플랜: 월 10,000자

### 4. 영상 스타일 (Phase별 진화)

**Phase 1 (MVP): 슬라이드쇼** ✅ 우선 구현
- 스톡 이미지 슬라이드쇼 (각 3~5초)
- TTS 음성 나레이션
- 텍스트 자막 오버레이
- 간단한 트랜지션 효과
- **비용: $0**

**Phase 2 (고도화): AI 아바타 추가**
- **D-ID API** (무료 5분/월 → $5.90/월)
- 리얼리스틱한 AI 아바타가 뉴스 전달
- 배경에 관련 이미지 표시
- 더 전문적인 느낌

### 5. 스톡 이미지
**Unsplash API** ✅ 무료
- 키워드 기반 검색
- 고해상도
- 상업적 이용 가능

**대안**: Pexels API, Pixabay API

### 6. 영상 편집
**Python 라이브러리: MoviePy**
- 이미지 + 음성 합성
- 자막 추가
- 트랜지션 효과
- 출력: MP4

### 7. 유튜브 업로드
**YouTube Data API v3**
- 영상 업로드
- 메타데이터 설정 (제목, 설명, 태그)
- 공개 상태 설정
- 재생목록 추가

### 8. 저장 및 기록
**Notion API**
- 제작 기록 저장
- 성과 추적

---

## 📊 세부 기능 명세

### 1. 뉴스 수집 Tool
```python
def collect_trending_economic_news(
    category: str = "경제",
    limit: int = 10,
    sort_by: str = "popularity"  # 조회수 기준
) -> List[NewsArticle]
```

**수집 항목**:
- 제목
- 본문 (첫 3~5 문단)
- 출처
- 게시일
- URL
- 조회수/인기도

**소스**:
- 네이버 뉴스 (크롤링)
- Google News API
- NewsAPI.org

### 2. AI 스크립트 생성 Tool
```python
def generate_video_script(
    news_article: NewsArticle,
    target_duration: int = 90  # 초
) -> VideoScript
```

**프롬프트 구조**:
```
당신은 친근한 경제 뉴스 해설자입니다.
다음 뉴스를 1분 30초 분량의 영상 스크립트로 작성하세요.

[요구사항]
- 쉽고 친근한 말투
- 핵심 3가지 포인트 강조
- 시청자에게 도움이 되는 정보
- "안녕하세요"로 시작, "구독과 좋아요 부탁드립니다"로 마무리

[뉴스 원문]
{news_content}

[출력 형식]
- 인트로 (10초)
- 본문 (70초)
- 마무리 (10초)
```

**출력**:
```json
{
  "intro": "안녕하세요! 오늘은 중요한 경제 뉴스를 전해드립니다.",
  "main_points": [
    "첫 번째 핵심: ...",
    "두 번째 핵심: ...",
    "세 번째 핵심: ..."
  ],
  "outro": "이상 오늘의 경제 뉴스였습니다. 구독과 좋아요 부탁드립니다!",
  "full_script": "...",
  "keywords": ["금리", "부동산", "투자"]
}
```

### 3. TTS 음성 생성 Tool
```python
def generate_voice(
    script: str,
    voice_id: str = "ko-KR-Neural2-A",  # 여성 목소리
    speed: float = 1.0
) -> AudioFile
```

**Google Cloud TTS 설정**:
- 언어: `ko-KR`
- 음성: `ko-KR-Neural2-A` (여성) 또는 `ko-KR-Neural2-C` (남성)
- 속도: 1.0 (보통)
- 출력: MP3 파일

### 4. 이미지 수집 Tool
```python
def fetch_stock_images(
    keywords: List[str],
    count: int = 5
) -> List[ImageFile]
```

**Unsplash API**:
- 키워드 기반 검색
- 고해상도 다운로드
- 크레딧 정보 포함

### 5. 영상 생성 Tool
```python
def create_video(
    script: VideoScript,
    audio_file: AudioFile,
    images: List[ImageFile],
    avatar_option: str = "static"  # "static" 또는 "ai_avatar"
) -> VideoFile
```

**MoviePy 처리**:
1. 이미지 슬라이드쇼 생성 (각 3~5초)
2. TTS 음성 추가
3. 자막 오버레이 (선택)
4. 인트로/아웃트로 추가
5. 배경음악 추가 (선택, 저작권 무료)
6. 출력: 1920x1080, MP4, H.264

**AI 아바타 (Phase 2)**:
- D-ID API 호출
- 아바타 + TTS 결합
- 배경 이미지 합성

### 6. 메타데이터 생성 Tool
```python
def generate_youtube_metadata(
    script: VideoScript,
    news_article: NewsArticle
) -> YouTubeMetadata
```

**생성 항목**:
- **제목**: "📊 [경제뉴스] {핵심 키워드} - {핵심 내용 요약}"
  - 예: "📊 [경제뉴스] 금리 인하 가능성 - 부동산 시장 영향은?"
- **설명**: 
  ```
  오늘의 경제 뉴스를 쉽게 설명해드립니다!
  
  📌 핵심 내용
  - {포인트 1}
  - {포인트 2}
  - {포인트 3}
  
  🔗 원문 출처: {news_url}
  
  #경제뉴스 #투자 #재테크
  ```
- **태그**: keywords 기반 자동 생성
- **카테고리**: "뉴스 및 정치" (25)
- **공개 상태**: "공개" (public)

### 7. 유튜브 업로드 Tool
```python
def upload_to_youtube(
    video_file: VideoFile,
    metadata: YouTubeMetadata,
    playlist_id: Optional[str] = None
) -> UploadResult
```

**YouTube API 설정**:
- OAuth 2.0 인증
- `youtube.videos.insert` 사용
- 재생목록 자동 추가 (있을 경우)

**재생목록 설명**:
- 재생목록 = 유튜브 채널의 영상 묶음
- 예: "2025년 1월 경제뉴스" 재생목록
- 장점: 시청자가 관련 영상을 한 번에 볼 수 있음

### 8. Notion 기록 Tool
```python
def save_to_notion(
    video_info: VideoInfo,
    upload_result: UploadResult
) -> None
```

**기록 항목**:
- 제작 일시
- 뉴스 제목 및 출처
- 영상 제목
- 유튜브 URL
- 조회수 (추후 업데이트)
- 상태 (완료/실패)

---

## 🎬 Multi-Agent 구조 (Google ADK)

### Agent 구성 (4개의 전문 Agent)

#### 1. Orchestrator Agent (통제 Agent)
```python
from google.genai import Agent

orchestrator_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="video_creation_orchestrator",
    instruction="""
당신은 영상 제작 워크플로우를 조율하는 Orchestrator입니다.

**역할**:
다른 Agent들을 순차적으로 호출하여 전체 프로세스를 관리합니다.

**워크플로우**:
1. News Collector Agent 호출 → 뉴스 데이터 받기
2. Content Creator Agent 호출 → 스크립트, 음성, 이미지 받기
3. Video Producer Agent 호출 → 완성된 영상 받기
4. Publisher Agent 호출 → 업로드 결과 받기

**오류 처리**:
- 각 Agent 실패 시 재시도 (최대 3회)
- 치명적 오류 발생 시 전체 프로세스 중단 및 로그 기록
"""
)
```

#### 2. News Collector Agent (뉴스 수집 Agent)
```python
news_collector_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="news_collector",
    tools=[
        Tool(function_declarations=[
            collect_trending_economic_news_tool,
            validate_news_content_tool
        ])
    ],
    instruction="""
당신은 경제 뉴스를 수집하고 검증하는 전문가입니다.

**작업 순서**:
1. collect_trending_economic_news_tool 호출
   - 최신 경제 뉴스 중 인기 기사 수집
   - 조회수, 댓글 수, 신뢰도 고려
   
2. validate_news_content_tool 호출
   - 뉴스 품질 검증 (저작권, 내용 충실성)
   - 영상화하기 적합한지 판단

**반환값**:
{
  "title": "뉴스 제목",
  "content": "본문 (3-5 문단)",
  "url": "원문 URL",
  "source": "출처",
  "published_at": "게시 시간",
  "keywords": ["키워드1", "키워드2"]
}
"""
)
```

#### 3. Content Creator Agent (콘텐츠 제작 Agent)
```python
content_creator_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="content_creator",
    tools=[
        Tool(function_declarations=[
            generate_video_script_tool,
            generate_voice_tool,
            fetch_stock_images_tool
    Multi-Agent 실행 패턴 (main.py)
```python
import asyncio
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

async def run_video_creation_pipeline():
    """Multi-Agent 파이프라인 실행"""
    
    # 1. 세션 서비스 초기화
    session_service = InMemorySessionService()
    
    # 2. Orchestrator Agent Runner 생성
    orchestrator_runner = Runner(
        app_name="auto_video_creator",
        agent=orchestrator_agent,
        session_service=session_service
    )
    
    # 3. 각 전문 Agent Runner 생성
    news_runner = Runner(
        app_name="news_collector",
        agent=news_collector_agent,
        session_service=session_service
    )
    
    content_runner = Runner(
        app_name="content_creator",
        agent=content_creator_agent,
        session_service=session_service
    )
    
    video_runner = Runner(
        app_name="video_producer",
        agent=video_producer_agent,
        session_service=session_service
    )
    
    publisher_runner = Runner(
        app_name="publisher",
        agent=publisher_agent,
        session_service=session_service
    )
    
    # 4. 세션 생성
    session = session_service.create_session(
        app_name="auto_video_creator",
        user_id="system"
    )
    
    print("🎬 경제 뉴스 영상 자동 제작 시작...")
    
    # 5. Agent 1: 뉴스 수집
    print("\n📰 [1/4] 뉴스 수집 중...")
    news_data = None
    async for event in news_runner.run_async(
        session_id=session.id,
        user_id="system",
        new_message=types.Content(
            role="user",
            parts=[types.Part(text="인기 경제 뉴스 1개 수집")]
        )
    ):
        if event.turn_complete:
            news_data = event.response
            print(f"✅ 뉴스 수집 완료: {news_data.get('title')}")
    
    # 6. Agent 2: 콘텐츠 생성
    print("\n🎨 [2/4] 콘텐츠 생성 중...")
    content_data = None
    async for event in content_runner.run_async(
        session_id=session.id,
        user_id="system",
        new_message=types.Content(
            role="user",
            parts=[types.Part(text=f"다음 뉴스로 영상 콘텐츠 제작: {news_data}")]
        )
    ):
        if event.turn_complete:
            content_data = event.response
            print(f"✅ 스크립트, 음성, 이미지 준비 완료")
    
    # 7. Agent 3: 영상 제작
    print("\n🎥 [3/4] 영상 편집 중...")
    video_data = None
    async for event in video_runner.run_async(
        session_id=session.id,
        user_id="system",
        new_message=types.Content(
            role="user",
            parts=[types.Part(text=f"다음 콘텐츠로 영상 제작: {content_data}")]
        )
    ):
        if event.turn_complete:
            video_data = event.response
            print(f"✅ 영상 제작 완료: {video_data.get('video_path')}")
    
    # 8. Agent 4: 업로드 및 기록
    print("\n📤 [4/4] 유튜브 업로드 중...")
    result = None
    async for event in publisher_runner.run_async(
        session_id=session.id,
        user_id="system",
        new_message=types.Content(
            role="user",
            parts=[types.Part(text=f"다음 영상 업로드: {video_data}")]
        )
    ):
        if event.turn_complete:
            result = event.response
            print(f"✅ 업로드 완료!")
            print(f"   YouTube: {result.get('youtube_url')}")
            print(f"   Notion: {result.get('notion_page_url')}")
    
    print("\n🎉 전체 프로세스 완료!")
    return result

# 실행
if __name__ == "__main__":
    asyncio.run(run_video_creation_pipeline()
    model="gemini-2.0-flash-exp",
    name="video_producer",
    tools=[
        Tool(function_declarations=[
            create_video_tool,
            add_subtitles_tool,
            add_effects_tool
        ])
    ],
    instruction="""
당신은 영상 편집 전문가입니다.

**입력**: Content Creator Agent가 전달한 스크립트, 음성, 이미지

**작업 순서**:
1. create_video_tool 호출
   - MoviePy로 이미지 슬라이드쇼 생성
   - TTS 음성 동기화
   
2. add_subtitles_tool 호출
   - 스크립트 기반 자막 추가
   - 타이밍 자동 조정
   
3. add_effects_tool 호출 (선택)
   - 페이드 인/아웃
   - 트랜지션 효과

**반환값**:
{
  "video_path": "output/videos/xxx.mp4",
  "duration": 90,
  "resolution": "1920x1080"
}
"""
)
```

#### 5. Publisher Agent (배포 Agent)
```python
publisher_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="publisher",
    tools=[
        Tool(function_declarations=[
            generate_youtube_metadata_tool,
            upload_to_youtube_tool,
            save_to_notion_tool
        ])
    ],
    instruction="""
당신은 영상 배포 및 기록 담당자입니다.

**입력**: Video Producer Agent가 전달한 완성 영상

**작업 순서**:
1. generate_youtube_metadata_tool 호출
   - SEO 최적화된 제목, 설명, 태그 생성
   
2. upload_to_youtube_tool 호출
   - YouTube API로 영상 업로드
   - 공개 상태: 공개
   
3. save_to_notion_tool 호출
   - 제작 기록 저장
   - 성과 추적용 데이터

**반환값**:
{
  "youtube_url": "https://youtube.com/watch?v=xxx",
  "notion_page_url": "https://notion.so/xxx"
}
"""
)
```

### Runner 실행 패턴
```python
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google import genai
from google.genai import types

# 세션 서비스 초기화
session_service = InMemorySessionService()
session = session_service.create_session(
    app_name="auto_video_creator",
    user_id="system"
)

# Runner 생성
runner = Runner(
    app_name="auto_video_creator",
    agent=video_creator_agent,
    session_service=session_service
)

# 비동기 실행
async for event in runner.run_async(
    session_id=session.id,
    user_id="system",
    new_message=types.Content(
        role="user",
        parts=[types.Part(text="경제 뉴스 영상 1개 제작해주세요")]
    )
):
    if event.turn_complete:
        # 최종 결과 처리
        print(f"✅ 영상 제작 완료: {event.response}")
```

### Tool 함수 예시 (ADK 스타일)
```python
from google.genai.types import FunctionDeclaration

# 1. 뉴스 수집 Tool
collect_trending_economic_news_tool = FunctionDeclaration(
    name="collect_trending_economic_news",
    description="최신 경제 뉴스 중 조회수가 높은 기사를 수집합니다.",
    parameters={
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "description": "뉴스 카테고리 (기본값: 경제)"
            },
            "limit": {
                "type": "integer",
                "description": "수집할 뉴스 개수 (기본값: 1)"
            }
        }
    }
)

# 실제 구현 함수
def collect_trending_economic_news(category: str = "경제", limit: int = 1) -> dict:
    """뉴스 수집 로직"""
    # NewsAPI 호출
    # ...
    return {
        "title": "금리 인하 가능성 커져",
        "content": "한국은행이...",
        "url": "https://news.example.com/123",
        "source": "경제신문",
        "published_at": "2025-12-02"
    }
```

---

## 📅 개발 로드맵

### Week 1: 기반 구축
- [x] 기획서 작성
- [ ] 프로젝트 구조 생성
- [ ] 필요한 API 키 발급
  - NewsAPI.org
  - Google Cloud TTS
  - Unsplash
  - YouTmain.py                         # CLI 실행 진입점 ⭐
│   │
│   ├── agents/                         # 🆕 Multi-Agent 구조
│   │   ├── __init__.py
│   │   ├── orchestrator_agent.py       # Orchestrator Agent
│   │   ├── news_collector_agent.py     # News Collector Agent
│   │   ├── content_creator_agent.py    # Content Creator Agent
│   │   ├── video_producer_agent.py     # Video Producer Agent
│   │   └── publisher_agent.py          # Publisher Agent
│   │
│   ├── tools/                          # Agent별 Tool 함수
│   │   ├── __init__.py
│   │   ├── news_tools.py               # 뉴스 수집/검증 Tool
│   │   ├── content_tools.py            # 스크립트/TTS/이미지 Tool
│   │   ├── video_tools.py              # 영상 편집/자막/효과 Tool
│   │   └── publish_tools.py            # 메타데이터/업로드/Notion Tool
│   │
│   ├── prompts/
│   │   ├── orchestrator.txt            # Orchestrator 프롬프트
│   │   ├── news_collector.txt          # News Collector 프롬프트
│   │   ├── content_creator.txt         # Content Creator 프롬프트
│   │   ├── video_producer.txt          # Video Producer 프롬프트
│   │   ├── publisher.txt               # Publisher 프롬프트
│   │   ├── script_generation.txt       # 스크립트 생성 프롬프트
│   │   └── metadata_generation.txt     # 메타데이터 프롬프트
│   │
│   └── utils/
│       ├── config.py                   # 설정 로드
│       └── logger.py   

### Week 5: 자동화 (Phase 2)
- [ ] 스케줄링 구현 (하루 3번)
- [ ] 에러 핸들링 및 재시도 로직
- [ ] 로깅 및 모니터링

### Week 6: 고도화 (Phase 2)
- [ ] AI 아바타 통합 (D-ID API)
- [ ] 썸네일 자동 생성
- [ ] 성과 분석 대시보드

---

## 💰 예상 비용

### 무료 범위 (MVP)
- ✅ Google Gemini API: 무료 (일일 1,500 요청)
- ✅ Google Cloud TTS: 무료 (월 100만 자)
- ✅ Unsplash API: 무료 (시간당 50 요청)
- ✅ YouTube API: 무료 (일일 10,000 쿼리)
- ✅ NewsAPI.org: 무료 (일 100 요청)

**총 비용: $0/월** (제한 내 사용 시)

### 유료 확장 시
- D-ID AI 아바타: $5.90/월 (15분 영상)
- MoviePy: 무료 (오픈소스)

---

## ⚠️ 주의사항 및 제약

### 법적 이슈
1. **저작권**: 뉴스 원문을 그대로 사용하지 않고 AI로 재구성
2. **출처 표기**: 원본 뉴스 출처 명시
3. **음악**: 저작권 무료 음악만 사용

### 기술적 제약
1. **API 할당량**: 무료 플랜 제한
2. **영상 품질**: 초기에는 기본 수준
3. **처리 시간**: 영상 1개당 3~5분 소요

### 윤리적 고려
1. **정확성**: 뉴스 내용 왜곡 방지
2. **중립성**: 편향된 해석 지양
3. **투명성**: AI 생성 콘텐츠임을 명시

---

## 🎯 성공 지표 (KPI)

### Phase 1 (MVP)
- [ ] 뉴스 → 영상 자동 생성 성공률 > 90%
- [ ] 유튜브 업로드 성공률 > 95%
- [ ] 영상 1개 제작 시간 < 5분

### Phase 2 (자동화)
- [ ] 하루 3회 자동 실행 안정성
- [ ] 에러 발생률 < 5%
- [ ] 평균 조회수 > 100회 (1주일 내)

---

## 📁 프로젝트 구조 (최종)

```
youtube-search-agent/
├── auto_video_agent/
│   ├── __init__.py
│   ├── agent.py                    # 메인 Agent 정의
│   ├── main.py                     # CLI 실행 진입점 ⭐
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── news_collector.py       # Tool 1: 뉴스 수집
│   │   ├── script_generator.py     # Tool 2: 스크립트 생성 (내부에서 Gemini 호출)
│   │   ├── tts_generator.py        # Tool 3: TTS 음성
│   │   ├── image_fetcher.py        # Tool 4: 이미지 수집
│   │   ├── video_creator.py        # Tool 5: 영상 편집 (MoviePy)
│   │   ├── metadata_generator.py   # Tool 6: 메타데이터 생성 (내부에서 Gemini 호출)
│   │   ├── youtube_uploader.py     # Tool 7: 유튜브 업로드
│   │   └── notion_logger.py        # Tool 8: Notion 기록
│   ├── prompts/
│   │   ├── agent_instruction.txt   # Agent 시스템 프롬프트
│   │   ├── script_prompt.txt       # 스크립트 생성 프롬프트
│   │   └── metadata_prompt.txt     # 메타데이터 생성 프롬프트
│   └── utils/
│       ├── config.py                # 설정 로드
│       └── logger.py                # 로깅 유틸
├── assets/
│   ├── intro.mp4                   # 인트로 영상 (선택)
│   ├── outro.mp4                   # 아웃트로 영상 (선택)
│   └── avatar.png                  # 기본 아바타 이미지
├── output/                          # 생성된 파일 저장
│   ├── audio/                       # TTS 음성 파일
│   ├── images/                      # 다운로드한 이미지
│   └── videos/                      # 최종 영상
├── logs/                            # 로그 파일
│   └── auto_video_YYYYMMDD.log
├── run_auto_video.bat               # Windows 실행 스크립트 ⭐
├── requirements_video.txt           # 의존성
└── .env                             # API 키
```

**주요 변경점**:
- ❌ `app_video.py` 삭제 (UI 불필요)
- ✅ `main.py` 추가 (CLI 진입점)
- ✅ `run_auto_video.bat` (간단 실행)
- ✅ `output/` 폴더 구조화

---

## 🚀 실행 방법

### 수동 실행 (테스트/개발)
```bash
# 방법 1: Python 직접 실행
python auto_video_agent/main.py

# 방법 2: Batch 파일 실행
run_auto_video.bat
```

### 자동 실행 (하루 3번)
**Windows 작업 스케줄러 설정**
1. 작업 스케줄러 실행
2. "기본 작업 만들기" 클릭
3. 트리거: 매일 반복 (9시, 14시, 20시)
4. 작업: `run_auto_video.bat` 실행
5. 완료!

### 로그 확인
```bash
# 최신 로그 확인
type logs\auto_video_YYYYMMDD.log
```

---

## 🚀 다음 단계

### 즉시 시작
1. ✅ **기획서 검토 및 승인** ← 현재 단계
2. [ ] API 키 발급
   - NewsAPI.org 가입
   - Google Cloud TTS 활성화
   - Unsplash API 키 발급
   - YouTube OAuth 설정
3. [ ] 개발 환경 구축
4. [ ] MVP 개발 시작 (UI 없이 CLI만)

---

## ❓ FAQ

### Q1: 재생목록이 뭔가요?
**A**: 유튜브 채널에서 영상을 주제별로 묶어놓는 기능입니다.

예시:
- "2025년 1월 경제뉴스" 재생목록
- "부동산 관련 뉴스" 재생목록
- "주식 시장 분석" 재생목록

장점:
- 시청자가 관련 영상을 연속으로 시청 가능
- 채널 정리 및 체류 시간 증가
- SEO 효과

자동 추가 예시:
```python
playlist_id = "PLxxxxxxxxxxxxx"  # 미리 만든 재생목록 ID
upload_to_youtube(video, metadata, playlist_id=playlist_id)
```

### Q2: 하루 3번은 언제 실행하나요?
**A**: 스케줄링 예시 (조정 가능):
- 오전 9시: 아침 경제 뉴스
- 오후 2시: 점심 경제 뉴스
- 오후 8시: 저녁 경제 뉴스

구현:
- Windows 작업 스케줄러
- 또는 Python `schedule` 라이브러리

### Q3: AI 아바타가 비싸지 않나요?
**A**: 초기에는 **정적 이미지 + 자막**으로 시작 (무료)
- Phase 1: 슬라이드쇼 스타일
- Phase 2: AI 아바타 추가 (D-ID 무료 플랜 5분/월)
- 성과가 좋으면 유료 플랜 전환

---

## ✅ 기획서 승인 체크리스트

검토 항목:
- [ ] 전체 워크플로우 이해
- [ ] 기술 스택 확인
- [ ] 예상 비용 확인 (무료 범위)
- [ ] 법적 이슈 확인
- [ ] 개발 일정 확인

**승인 후 다음 단계**: API 키 발급 및 개발 착수

---

**작성자**: GitHub Copilot  
**문의**: 기획서 수정 사항이나 질문이 있으면 말씀해주세요!
