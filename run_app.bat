@echo off
echo ============================================
echo   YouTube Analysis Agent - Web Interface
echo ============================================
echo.

REM 가상환경 활성화
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found!
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

echo.
echo Starting Streamlit server...
echo Browser will open at http://localhost:8501
echo.
streamlit run app.py --server.port 8501 --server.address localhost
