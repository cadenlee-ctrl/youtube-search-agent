# YouTube OAuth 2.0 설정 가이드

YouTube Data API를 사용한 비디오 업로드를 위해서는 OAuth 2.0 인증이 필요합니다.

## 1️⃣ Google Cloud Console 설정

### 1. YouTube Data API v3 활성화

1. [Google Cloud Console](https://console.cloud.google.com) 접속
2. 프로젝트 선택: `gemini-api2-471703`
3. **API 및 서비스 > 라이브러리** 메뉴로 이동
4. "YouTube Data API v3" 검색
5. **사용 설정** 클릭

### 2. OAuth 2.0 클라이언트 ID 생성

1. **API 및 서비스 > 사용자 인증 정보** 메뉴로 이동
   - 직접 링크: https://console.cloud.google.com/apis/credentials
2. **+ 사용자 인증 정보 만들기** 클릭
3. **OAuth 클라이언트 ID** 선택
4. 동의 화면 구성 (처음 설정하는 경우):
   - User Type: **외부** 선택
   - 앱 이름: `Auto Video Agent`
   - 사용자 지원 이메일: 본인 이메일
   - 개발자 연락처 정보: 본인 이메일
   - **저장 후 계속** 클릭
   - 범위 추가: 건너뛰기
   - 테스트 사용자: 본인 이메일 추가 (필수!)
5. 애플리케이션 유형: **데스크톱 앱** 선택
6. 이름: `YouTube Upload Client` 입력
7. **만들기** 클릭
8. **JSON 다운로드** 클릭

### 3. client_secret.json 저장

다운로드한 JSON 파일을 프로젝트 루트 디렉토리에 `client_secret.json` 이름으로 저장:

```
youtube-search-agent/
├── client_secret.json  ← 여기에 저장
├── .env
├── test_youtube_upload.py
└── ...
```

## 2️⃣ 테스트 실행

### 방법 1: 테스트 스크립트 실행

```powershell
python test_youtube_upload.py
```

### 방법 2: 직접 코드 작성

```python
from auto_video_agent.tools.publish_tools import upload_to_youtube, generate_youtube_metadata

# 메타데이터 생성
metadata = generate_youtube_metadata(
    news_title="테스트 비디오",
    script_data={'intro': '인트로', 'main_content': '본문'},
    keywords=["테스트", "AI"]
)

# 업로드
result = upload_to_youtube(
    video_path="output/videos/video_20251202_174452.mp4",
    metadata=metadata,
    privacy="unlisted"  # public, private, unlisted
)

print(f"업로드 완료: {result['youtube_url']}")
```

## 3️⃣ OAuth 2.0 인증 과정

### 첫 실행 시

1. 스크립트 실행 시 브라우저가 자동으로 열립니다
2. Google 계정으로 로그인 (테스트 사용자로 등록한 계정)
3. "Google에서 확인하지 않은 앱" 경고가 나타남
   - **고급** 클릭
   - **[앱 이름]으로 이동(안전하지 않음)** 클릭
4. 권한 승인:
   - "YouTube 계정의 YouTube 동영상 관리" 권한 허용
5. 인증 완료 후 브라우저 탭 닫기
6. `token.pickle` 파일이 자동 생성됨

### 이후 실행 시

- `token.pickle` 파일이 있으면 자동으로 인증됨
- 브라우저 열림 없이 바로 업로드 진행

## 4️⃣ 주의사항

### ⚠️ API 할당량

YouTube Data API v3는 일일 할당량이 있습니다:
- 기본 할당량: 10,000 units/day
- 비디오 업로드: 1,600 units/upload
- 하루 약 6개 비디오 업로드 가능

### 🔒 보안

- `client_secret.json`: OAuth 클라이언트 시크릿 (공개 금지)
- `token.pickle`: 사용자 인증 토큰 (공개 금지)
- `.gitignore`에 추가 필수:

```gitignore
client_secret.json
token.pickle
```

### 🎯 Privacy 설정

- `public`: 공개 (모든 사용자 검색 가능)
- `unlisted`: 비공개 목록 (링크 있는 사람만 시청)
- `private`: 비공개 (본인만 시청)

**테스트 시에는 `unlisted` 권장**

## 5️⃣ 문제 해결

### "OAuth 클라이언트를 만들려면 먼저 동의 화면을 구성해야 합니다"

- OAuth 동의 화면 설정 필요
- 위 2단계의 "동의 화면 구성" 참고

### "Access blocked: This app's request is invalid"

- 테스트 사용자에 본인 이메일 추가 필요
- OAuth 동의 화면 > 테스트 사용자 섹션에서 추가

### "The request cannot be completed because you have exceeded your quota"

- 일일 할당량 초과
- 다음 날까지 대기하거나 할당량 증가 요청

### "Token has been expired or revoked"

- `token.pickle` 파일 삭제 후 재인증
- 다시 브라우저로 로그인 필요

## 6️⃣ 참고 자료

- [YouTube Data API v3 문서](https://developers.google.com/youtube/v3)
- [OAuth 2.0 인증 가이드](https://developers.google.com/youtube/v3/guides/authentication)
- [API 할당량 정책](https://developers.google.com/youtube/v3/determine_quota_cost)
- [Python Quickstart](https://developers.google.com/youtube/v3/quickstart/python)
