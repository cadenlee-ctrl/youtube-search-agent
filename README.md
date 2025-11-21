# YouTube Content Analyzer Agent

Google Agent Kit을 사용한 YouTube 콘텐츠 분석 에이전트입니다.

## 기능

### 1. 영상 콘텐츠 분석
- ✅ YouTube 영상의 음성을 텍스트로 추출 (Google Cloud Speech-to-Text API)
- ✅ AI 기반 텍스트 오타 자동 교정 (말투는 유지)
- ✅ 콘텐츠 구조 분석 (인트로, 본문, 마무리)
- ✅ 조회수 성공 요인 파악
- ✅ 핵심 키워드 및 주제 추출

### 2. 댓글 분석
- ✅ YouTube Data API v3로 댓글 수집
- ✅ 시청자 반응 검토 및 요약
- ✅ 긍정/부정 피드백 분류
- ✅ 개선점 도출

### 3. 다음 콘텐츠 제안
- ✅ 댓글 반응 기반 콘텐츠 아이디어 제시
- ✅ 타겟 오디언스 분석
- ✅ 차별화 포인트 제안

## 필수 요구사항

### 1. Google Cloud 설정
```bash
# Google Cloud SDK 설치 후
gcloud auth application-default login

# 또는 서비스 계정 키 사용
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"
```

### 2. API 활성화
- **Google Cloud Speech-to-Text API** 활성화
- **YouTube Data API v3** 활성화 및 API 키 발급

### 3. 환경 변수 설정
```bash
# .env 파일 생성
YOUTUBE_API_KEY=your_youtube_api_key_here
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json
```

## 설치

```bash
# 의존성 설치
pip install -r requirements.txt
```

## 사용법

### 1. 전체 분석 (추천)
```python
from my_agent.agent import analyze_youtube_video

result = analyze_youtube_video(
    video_url="https://www.youtube.com/watch?v=VIDEO_ID",
    youtube_api_key="YOUR_API_KEY",  # 또는 환경변수 사용
    language_code="ko-KR",  # 한국어
    max_comments=100
)

# 결과 출력
print("메타데이터:", result['metadata'])
print("원본 텍스트:", result['raw_transcript'][:200])
print("교정된 텍스트:", result['corrected_transcript'][:200])
print("콘텐츠 분석:", result['content_analysis'])
print("댓글 분석:", result['comment_analysis'])
print("다음 콘텐츠 제안:", result['next_content_suggestions'])
```

### 2. 텍스트만 추출
```python
from my_agent.agent import get_video_transcript

transcript = get_video_transcript(
    video_url="https://www.youtube.com/watch?v=VIDEO_ID",
    language_code="ko-KR",
    fix_errors=True  # 오타 교정
)

print(transcript)
```

### 3. 댓글만 분석
```python
from my_agent.agent import get_video_comments_analysis

result = get_video_comments_analysis(
    video_url="https://www.youtube.com/watch?v=VIDEO_ID",
    youtube_api_key="YOUR_API_KEY",
    max_comments=100
)

print("댓글 분석:", result['analysis'])
```

### 4. Google Agent Kit 사용
```bash
# 에이전트 실행
adk run my_agent
```

## 주요 함수

### `analyze_youtube_video()`
전체 분석 파이프라인 실행

**반환값:**
- `metadata`: 영상 메타데이터 (제목, 조회수, 좋아요 등)
- `raw_transcript`: 원본 음성 인식 텍스트
- `corrected_transcript`: 오타가 수정된 텍스트
- `content_analysis`: 콘텐츠 구조 및 성공 요인 분석
- `comments`: 수집된 댓글 리스트
- `comment_analysis`: 댓글 분석 결과
- `next_content_suggestions`: 다음 콘텐츠 제안

### `get_video_transcript()`
영상의 텍스트만 추출

### `get_video_comments_analysis()`
댓글만 분석

## 주의사항

### 비용 관련
- **Google Cloud Speech-to-Text**: 처음 60분 무료, 이후 유료
- **YouTube Data API v3**: 무료 할당량 있음 (일일 10,000 쿼리)

### 제한사항
- 영상 길이가 길수록 Speech-to-Text 처리 시간 증가
- 댓글이 비활성화된 영상은 댓글 분석 불가
- 자동 생성 자막이 없는 영상은 음성 인식 필수

## 트러블슈팅

### 1. Speech-to-Text API 인증 오류
```bash
gcloud auth application-default login
```

### 2. YouTube API 할당량 초과
- API 콘솔에서 할당량 확인
- 요청 수 줄이기 또는 다음 날까지 대기

### 3. 음성 인식 실패
- 영상에 음성이 있는지 확인
- 언어 코드가 올바른지 확인 (한국어: `ko-KR`)
- 네트워크 연결 확인

## 라이선스
MIT License
