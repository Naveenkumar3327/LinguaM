$ErrorActionPreference = "Continue"
$logFile = "C:\Users\Naveen\.gemini\antigravity-ide\scratch\linguam\deploy_output.log"

function Log($msg) {
    $timestamp = Get-Date -Format "HH:mm:ss"
    $line = "[$timestamp] $msg"
    Write-Host $line
    Add-Content -Path $logFile -Value $line
}

# Clear old log
if (Test-Path $logFile) { Remove-Item $logFile }

Log "=== LinguaM Docker Deployment Started ==="
Log "Checking Docker..."
$v = docker --version 2>&1
Log "Docker: $v"

Log ""
Log "=== STEP 1: Building Backend Image ==="
$proc = Start-Process -FilePath "docker" -ArgumentList "build -t linguam-backend -f backend/Dockerfile ." `
    -WorkingDirectory "C:\Users\Naveen\.gemini\antigravity-ide\scratch\linguam" `
    -Wait -PassThru -NoNewWindow -RedirectStandardOutput "$logFile.backend.txt" -RedirectStandardError "$logFile.backend.err.txt"

$backendOut = Get-Content "$logFile.backend.txt" -ErrorAction SilentlyContinue
$backendErr = Get-Content "$logFile.backend.err.txt" -ErrorAction SilentlyContinue
($backendOut + $backendErr) | ForEach-Object { Log $_ }

if ($proc.ExitCode -eq 0) {
    Log "✅ Backend image built successfully!"
} else {
    Log "❌ Backend build FAILED (exit code: $($proc.ExitCode))"
    Log "Check errors above. Stopping deployment."
    exit 1
}

Log ""
Log "=== STEP 2: Building Frontend Image ==="
$proc2 = Start-Process -FilePath "docker" -ArgumentList "build -t linguam-frontend ./frontend" `
    -WorkingDirectory "C:\Users\Naveen\.gemini\antigravity-ide\scratch\linguam" `
    -Wait -PassThru -NoNewWindow -RedirectStandardOutput "$logFile.frontend.txt" -RedirectStandardError "$logFile.frontend.err.txt"

$frontendOut = Get-Content "$logFile.frontend.txt" -ErrorAction SilentlyContinue
$frontendErr = Get-Content "$logFile.frontend.err.txt" -ErrorAction SilentlyContinue
($frontendOut + $frontendErr) | ForEach-Object { Log $_ }

if ($proc2.ExitCode -eq 0) {
    Log "✅ Frontend image built successfully!"
} else {
    Log "❌ Frontend build FAILED (exit code: $($proc2.ExitCode))"
    exit 1
}

Log ""
Log "=== STEP 3: Starting All Services with Docker Compose ==="
$proc3 = Start-Process -FilePath "docker" -ArgumentList "compose up -d" `
    -WorkingDirectory "C:\Users\Naveen\.gemini\antigravity-ide\scratch\linguam" `
    -Wait -PassThru -NoNewWindow -RedirectStandardOutput "$logFile.compose.txt" -RedirectStandardError "$logFile.compose.err.txt"

$composeOut = Get-Content "$logFile.compose.txt" -ErrorAction SilentlyContinue
$composeErr = Get-Content "$logFile.compose.err.txt" -ErrorAction SilentlyContinue
($composeOut + $composeErr) | ForEach-Object { Log $_ }

Log ""
Log "=== STEP 4: Checking Container Status ==="
$status = docker compose ps 2>&1
$status | ForEach-Object { Log $_ }

Log ""
Log "=== STEP 5: Health Check ==="
Start-Sleep -Seconds 15
$health = Invoke-WebRequest -Uri "http://localhost:5000/api/health" -UseBasicParsing -TimeoutSec 10 -ErrorAction SilentlyContinue
if ($health.StatusCode -eq 200) {
    Log "✅ Backend API is HEALTHY!"
    Log $health.Content
} else {
    Log "⚠️  Backend health check did not respond yet (may still be starting)"
}

Log ""
Log "=== DEPLOYMENT COMPLETE ==="
Log "Frontend: http://localhost"
Log "Backend:  http://localhost:5000/api/health"
Log "Logs:     docker compose logs -f"
