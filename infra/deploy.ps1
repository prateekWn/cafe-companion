# ==============================================================================
# The Café Companion — Deployment Script (PowerShell for Windows)
# Builds container using Cloud Build and deploys to Cloud Run with scale-to-zero.
# ==============================================================================

[CmdletBinding()]
param(
    [string]$ProjectId = $env:PROJECT_ID,
    [string]$Region = $env:REGION
)

if (-not $ProjectId) { $ProjectId = "buildingandexploring" }
if (-not $Region) { $Region = "asia-south1" }

$ServiceName = "cafe-companion"
$ArtifactRepo = "cafe-companion-repo"
$SaName = "$ServiceName-sa"
$SaEmail = "$SaName@$ProjectId.iam.gserviceaccount.com"
$ImageTag = "$Region-docker.pkg.dev/$ProjectId/$ArtifactRepo/$ServiceName`:latest"

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "🚀 Building and Deploying The Café Companion to Cloud Run" -ForegroundColor Green
Write-Host "Project:  $ProjectId"
Write-Host "Region:   $Region"
Write-Host "Service:  $ServiceName"
Write-Host "Image:    $ImageTag"
Write-Host "Identity: $SaEmail"
Write-Host "=================================================================="

# 1. Build and push container using Google Cloud Build
Write-Host "`nStep 1: Submitting build to Cloud Build..." -ForegroundColor Yellow
gcloud builds submit `
  --tag $ImageTag `
  --project=$ProjectId `
  .

# 2. Deploy container to Cloud Run
Write-Host "`nStep 2: Deploying container to Cloud Run..." -ForegroundColor Yellow
gcloud run deploy $ServiceName `
  --image=$ImageTag `
  --region=$Region `
  --project=$ProjectId `
  --service-account=$SaEmail `
  --allow-unauthenticated `
  --min-instances=0 `
  --max-instances=2 `
  --cpu=1 `
  --memory=512Mi `
  --concurrency=80 `
  --port=8080 `
  --timeout=60s `
  --set-env-vars="PROJECT_ID=$ProjectId,REGION=$Region,GEMINI_MODEL=gemini-2.5-flash,APP_ENV=production" `
  --quiet

# 3. Retrieve and print public service URL
$ServiceUrl = gcloud run services describe $ServiceName `
  --region=$Region `
  --project=$ProjectId `
  --format="value(status.url)"

Write-Host "`n==================================================================" -ForegroundColor Cyan
Write-Host "✅ Deployment Successful!" -ForegroundColor Green
Write-Host "Public URL: $ServiceUrl" -ForegroundColor Yellow
Write-Host "=================================================================="

# 4. Live Smoke Test
Write-Host "`nRunning live smoke verification..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$ServiceUrl/healthz" -Method Get
    if ($response.status -eq "healthy") {
        Write-Host "✅ Live health check passed at $ServiceUrl/healthz" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️ Health check query returned: $_" -ForegroundColor Red
}
