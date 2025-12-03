@echo off
chcp 65001 >nul
REM Auto Video Agent Launcher
echo ========================================
echo 경제 뉴스 자동 영상 제작 Agent 시작 중...
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [오류] Python이 설치되어 있지 않습니다!
    echo Python 3.10 이상을 설치해주세요: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv\" (
    echo [설치] 가상환경이 없습니다. 새로 생성합니다...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [오류] 가상환경 생성 실패!
        pause
        exit /b 1
    )
    echo [완료] 가상환경 생성 완료!
    echo.
)

REM Activate virtual environment
echo [실행] 가상환경 활성화 중...
call venv\Scripts\activate.bat

REM Check if requirements are installed
pip show streamlit >nul 2>&1
if %errorlevel% neq 0 (
    echo [설치] 필요한 라이브러리 설치 중...
    echo 이 작업은 몇 분 정도 소요될 수 있습니다...
    echo.
    
    REM 기본 패키지
    if exist "requirements.txt" (
        pip install -r requirements.txt
    )
    
    REM 영상 제작 패키지
    if exist "requirements_video.txt" (
        pip install -r requirements_video.txt
    )
    
    if %errorlevel% neq 0 (
        echo [오류] 라이브러리 설치 실패!
        pause
        exit /b 1
    )
    echo.
    echo [완료] 모든 라이브러리 설치 완료!
    echo.
)

REM Run Streamlit app
echo [실행] Auto Video Agent 시작 중...
echo 브라우저가 자동으로 열립니다...
echo 종료하려면 이 창에서 Ctrl+C를 누르세요.
echo.
streamlit run app_video.py

REM Deactivate when done
deactivate
