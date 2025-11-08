#!/usr/bin/env pwsh

# LOCAL DEVELOPMENT Restart Script
# This script restarts LOCAL FastAPI + Streamlit services only
# For Azure deployment, use: deploy_to_azure.ps1

Write-Host "[LOCAL] Local Development Restart Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Function to stop processes on specific ports
function Stop-ProcessOnPort {
    param([int]$Port)
    
    try {
        $process = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue | 
                  Select-Object -ExpandProperty OwningProcess -ErrorAction SilentlyContinue
        
        if ($process) {
            $procInfo = Get-Process -Id $process -ErrorAction SilentlyContinue
            if ($procInfo) {
                Write-Host "[STOP] Stopping process on port $Port ($($procInfo.ProcessName))" -ForegroundColor Yellow
                Stop-Process -Id $process -Force -ErrorAction SilentlyContinue
                Start-Sleep -Seconds 2
            }
        }
    }
    catch {
        Write-Host "No process found on port $Port" -ForegroundColor Gray
    }
}

# Step 1: Stop existing processes
Write-Host "`n[INFO] Step 1: Stopping existing processes..." -ForegroundColor Green
Stop-ProcessOnPort -Port 8000  # FastAPI default port
Stop-ProcessOnPort -Port 8501  # Streamlit default port

# Step 2: Activate virtual environment
Write-Host "`n[INFO] Step 2: Activating virtual environment..." -ForegroundColor Green
$venvPath = ".\.venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    & $venvPath
    Write-Host "[OK] Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Virtual environment not found at $venvPath" -ForegroundColor Red
    exit 1
}

# Step 3: Start FastAPI server in background
Write-Host "`n[INFO] Step 3: Starting FastAPI server..." -ForegroundColor Green
$apiJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & .\.venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
} -Name "FastAPI"

Write-Host "[OK] FastAPI server starting on http://localhost:8000" -ForegroundColor Green
Start-Sleep -Seconds 3

# Step 4: Start Streamlit
Write-Host "`n[INFO] Step 4: Starting Streamlit..." -ForegroundColor Green
Write-Host "[WEB] Opening Streamlit at http://localhost:8501" -ForegroundColor Cyan

# Start Streamlit and open browser
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& .\.venv\Scripts\python.exe -m streamlit run chatbot_ui.py --server.headless false --server.port 8501"

# Wait a moment for Streamlit to start
Start-Sleep -Seconds 3

# Open browser automatically
Start-Process "http://localhost:8501"

Write-Host "`n[SUCCESS] All services started successfully!" -ForegroundColor Green
Write-Host "[API] FastAPI: http://localhost:8000" -ForegroundColor Cyan
Write-Host "[CHAT] Streamlit: http://localhost:8501" -ForegroundColor Cyan
Write-Host "[DOCS] API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop all services" -ForegroundColor Yellow

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
}
finally {
    Write-Host "`n[STOP] Stopping all services..." -ForegroundColor Yellow
    Stop-Job -Name "FastAPI" -ErrorAction SilentlyContinue
    Remove-Job -Name "FastAPI" -ErrorAction SilentlyContinue
    Stop-ProcessOnPort -Port 8000
    Stop-ProcessOnPort -Port 8501
    Write-Host "[OK] All services stopped" -ForegroundColor Green
}
