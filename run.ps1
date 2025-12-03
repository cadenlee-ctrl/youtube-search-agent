# YouTube Analysis Agent Launcher (PowerShell)
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "YouTube Analysis Agent Starting..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
& "$PSScriptRoot\venv\Scripts\Activate.ps1"

# Run Streamlit app
streamlit run app_new.py

# Deactivate when done (happens automatically when script ends)
