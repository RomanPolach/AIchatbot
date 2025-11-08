#!/usr/bin/env pwsh

# Azure Deployment Script
# This script builds and deploys to Azure App Service, then starts local Streamlit

Write-Host "[AZURE] Azure Deployment Script" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan

# Step 1: Check if Azure CLI is logged in
Write-Host "`n[INFO] Step 1: Checking Azure login..." -ForegroundColor Green
try {
    $azAccount = az account show --output json 2>$null | ConvertFrom-Json
    Write-Host "[OK] Logged in as: $($azAccount.name)" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Not logged in to Azure. Run 'az login' first." -ForegroundColor Red
    exit 1
}

# Step 2: Build Docker image in Azure Container Registry
Write-Host "`n[INFO] Step 2: Building Docker image in ACR..." -ForegroundColor Green
Write-Host "[BUILD] This may take 2-5 minutes..." -ForegroundColor Yellow

try {
    $buildResult = az acr build --registry romanacr --image testapi:latest --no-logs . 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Docker image built successfully" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Build failed: $buildResult" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "[ERROR] Build failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Step 3: Restart Azure App Service (pulls new image)
Write-Host "`n[INFO] Step 3: Restarting Azure App Service..." -ForegroundColor Green
try {
    az webapp restart --name roman --resource-group AZure-ai
    Write-Host "[OK] Azure App Service restarted" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Failed to restart App Service: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Step 4: Wait for Azure to be ready
Write-Host "`n[INFO] Step 4: Waiting for Azure to start..." -ForegroundColor Green
Write-Host "[WAIT] Checking Azure API health..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check if Azure is running
try {
    $response = Invoke-WebRequest -Uri "https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net/" -UseBasicParsing -TimeoutSec 30
    if ($response.StatusCode -eq 200) {
        Write-Host "[OK] Azure API is running at: https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net" -ForegroundColor Green
    } else {
        Write-Host "[WARN] Azure returned status: $($response.StatusCode)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "[WARN] Azure not ready yet, continuing anyway..." -ForegroundColor Yellow
}

# Step 5: Start local Streamlit (pointing to Azure backend)
Write-Host "`n[INFO] Step 5: Starting local Streamlit..." -ForegroundColor Green

# Stop any existing Streamlit processes
Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle -like "*streamlit*"} | Stop-Process -Force -ErrorAction SilentlyContinue

# Activate virtual environment
$venvPath = ".\.venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    & $venvPath
    Write-Host "[OK] Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Virtual environment not found" -ForegroundColor Red
    exit 1
}

# Update environment to point to Azure backend
$env:API_BASE_URL = "https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net"

# Start Streamlit
Write-Host "[STREAMLIT] Starting with Azure backend..." -ForegroundColor Cyan
Write-Host "[WEB] Opening at: http://localhost:8501" -ForegroundColor Cyan

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd $PWD; .\.venv\Scripts\activate; `$env:API_BASE_URL='https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net'; python -m streamlit run chatbot_ui.py --server.headless false --server.port 8501"

# Wait for Streamlit to start
Start-Sleep -Seconds 3

# Open browser
Start-Process "http://localhost:8501"

Write-Host "`n[SUCCESS] Deployment complete!" -ForegroundColor Green
Write-Host "[AZURE] API: https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net" -ForegroundColor Cyan
Write-Host "[AZURE] Docs: https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net/docs" -ForegroundColor Cyan
Write-Host "[LOCAL] Streamlit: http://localhost:8501" -ForegroundColor Cyan
Write-Host "`nStreamlit is using Azure backend. Press Ctrl+C to stop." -ForegroundColor Yellow

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 5
        # Periodically check if Azure is still running
        try {
            $response = Invoke-WebRequest -Uri "https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net/" -UseBasicParsing -TimeoutSec 10
            if ($response.StatusCode -ne 200) {
                Write-Host "[WARN] Azure API seems down (status: $($response.StatusCode))" -ForegroundColor Yellow
            }
        } catch {
            Write-Host "[WARN] Cannot reach Azure API" -ForegroundColor Yellow
        }
    }
}
finally {
    Write-Host "`n[STOP] Stopping services..." -ForegroundColor Yellow
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle -like "*streamlit*"} | Stop-Process -Force -ErrorAction SilentlyContinue
    Write-Host "[OK] Services stopped" -ForegroundColor Green
}
