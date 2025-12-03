# YouTube 자동 업로드 설정 완료 ✅

## 📋 구현 내용

기존에 생성된 비디오를 YouTube에 자동 업로드하는 기능을 구현했습니다.

### 1. 업데이트된 파일

#### ✅ `auto_video_agent/tools/publish_tools.py`
- OAuth 2.0 인증 기반 YouTube Data API v3 연동
- Resumable upload 지원 (대용량 파일 업로드)
- 진행률 표시 (10% 단위)
- 메타데이터 자동 생성 (제목, 설명, 태그)

#### ✅ `test_youtube_upload.py`
- 기존 비디오 업로드 테스트 스크립트
- 비디오 경로: `output\videos\video_20251202_174452.mp4`
- Privacy: `unlisted` (테스트용)

#### ✅ `YOUTUBE_OAUTH_GUIDE.md`
- 상세한 OAuth 2.0 설정 가이드
- Google Cloud Console 설정 방법
- 문제 해결 가이드

#### ✅ `requirements.txt`
- `google-auth-oauthlib` 추가 (OAuth 2.0 인증)
- `google-auth-httplib2` 추가 (HTTP 통신)

#### ✅ `.gitignore`
- `client_secret.json` 추가 (OAuth 클라이언트 시크릿)
- `token.pickle` 추가 (사용자 인증 토큰)

---

## 🚀 사용 방법

### Step 1: OAuth 2.0 클라이언트 ID 생성

1. [Google Cloud Console - API 사용자 인증 정보](https://console.cloud.google.com/apis/credentials) 접속
2. 프로젝트 선택: `gemini-api2-471703`
3. **+ 사용자 인증 정보 만들기** → **OAuth 클라이언트 ID**
4. 애플리케이션 유형: **데스크톱 앱**
5. **JSON 다운로드** → `client_secret.json`으로 저장

### Step 2: YouTube Data API v3 활성화

1. [Google Cloud Console - API 라이브러리](https://console.cloud.google.com/apis/library)
2. "YouTube Data API v3" 검색
3. **사용 설정** 클릭

### Step 3: 테스트 실행

```powershell
python test_youtube_upload.py
```

**첫 실행 시:**
- 브라우저가 자동으로 열림
- Google 계정 로그인
- 권한 승인 (YouTube 동영상 관리)
- `token.pickle` 자동 생성

**이후 실행 시:**
- 자동 인증 (브라우저 열림 없음)
- 바로 업로드 진행

---

## 📊 업로드 결과

업로드가 성공하면 다음 정보가 출력됩니다:

```
✅ 업로드 성공!
============================================================
Video ID: XXXXXXXXXXX
URL: https://www.youtube.com/watch?v=XXXXXXXXXXX
Privacy: unlisted
Upload time: XX.X seconds
File size: XX.XX MB

🎥 비디오 보기: https://www.youtube.com/watch?v=XXXXXXXXXXX
```

---

## 🎯 메타데이터 설정

### 자동 생성되는 정보

- **제목**: 뉴스 제목 (최대 100자)
- **설명**: 
  - 뉴스 제목
  - 스크립트 인트로 (200자)
  - 메인 콘텐츠 (300자)
  - 키워드 태그
- **태그**: 
  - "경제", "뉴스", "경제뉴스"
  - 뉴스 키워드 (최대 15개)
- **카테고리**: 25 (News & Politics)
- **공개 설정**: unlisted (기본값)

### Privacy 옵션

```python
privacy = "unlisted"  # 링크 있는 사람만 시청
privacy = "private"   # 본인만 시청
privacy = "public"    # 공개 (검색 가능)
```

---

## ⚠️ 주의사항

### 1. API 할당량

- **일일 할당량**: 10,000 units
- **비디오 업로드**: 1,600 units/upload
- **하루 약 6개 비디오 업로드 가능**

### 2. 보안

**절대 공개 금지:**
- `client_secret.json` (OAuth 클라이언트 시크릿)
- `token.pickle` (사용자 인증 토큰)
- `.env` (API 키)

**이미 `.gitignore`에 추가되어 있음**

### 3. 테스트 사용자

OAuth 동의 화면에서 **테스트 사용자로 본인 이메일을 추가**해야 합니다:

1. [OAuth 동의 화면](https://console.cloud.google.com/apis/credentials/consent)
2. **테스트 사용자** 섹션
3. **+ ADD USERS** 클릭
4. 본인 Gmail 주소 입력

---

## 🔧 코드 사용 예시

### 기본 사용

```python
from auto_video_agent.tools.publish_tools import upload_to_youtube, generate_youtube_metadata

# 메타데이터 생성
metadata = generate_youtube_metadata(
    news_title="Netflix, Samsung TV 캐스팅 기능 종료",
    script_data={
        'intro': "Netflix의 Samsung TV 캐스팅 기능이 종료됩니다.",
        'main_content': "Netflix는 Samsung 스마트 TV에서..."
    },
    keywords=["Netflix", "Samsung", "TV"]
)

# YouTube 업로드
result = upload_to_youtube(
    video_path="output/videos/video_20251202_174452.mp4",
    metadata=metadata,
    privacy="unlisted"
)

print(f"업로드 완료: {result['youtube_url']}")
```

### Agent에 통합

```python
# auto_video_agent/agent.py에서 사용
from tools.publish_tools import upload_to_youtube, generate_youtube_metadata

# 4. Publisher SubAgent
publisher = Agent(
    name="publisher",
    model="gemini-2.0-flash-exp",
    system_instruction="YouTube 업로드 및 기록 담당",
    functions=[
        generate_youtube_metadata,
        upload_to_youtube,
        save_to_notion
    ]
)
```

---

## 📚 참고 문서

- [상세 설정 가이드](./YOUTUBE_OAUTH_GUIDE.md)
- [YouTube Data API v3 문서](https://developers.google.com/youtube/v3)
- [OAuth 2.0 인증 가이드](https://developers.google.com/youtube/v3/guides/authentication)

---

## 🎬 다음 단계

### 1. OAuth 2.0 설정 완료
- [ ] `client_secret.json` 생성 및 저장
- [ ] YouTube Data API v3 활성화
- [ ] 테스트 사용자 추가

### 2. 테스트 실행
- [ ] `python test_youtube_upload.py` 실행
- [ ] OAuth 인증 완료
- [ ] 업로드 성공 확인

### 3. 전체 파이프라인 통합
- [ ] `main.py`에 YouTube 업로드 통합
- [ ] News → Script → Images → Video → **YouTube Upload** 완성

---

## ✅ 완료 사항

- ✅ OAuth 2.0 인증 구현
- ✅ Resumable upload 지원
- ✅ 메타데이터 자동 생성
- ✅ 진행률 표시
- ✅ 에러 핸들링
- ✅ 테스트 스크립트 작성
- ✅ 설정 가이드 문서화
- ✅ `.gitignore` 보안 설정

**YouTube 자동 업로드 기능 구현 완료! 🎉**
