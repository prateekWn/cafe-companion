# ==============================================================================
# The Café Companion — Teardown Script (PowerShell for Windows)
# Safely removes all deployed resources to avoid ongoing charges.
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
$AssetBucket = "$ProjectId-$ServiceName-assets"

Write-Host "==================================================================" -ForegroundColor Red
Write-Host "⚠️  WARNING: You are about to TEAR DOWN all Café Companion resources" -ForegroundColor Red
Write-Host "Project: $ProjectId"
Write-Host "Region:  $Region"
Write-Host "=================================================================="

$Confirm = Read-Host "Type 'DELETE' to confirm complete teardown"
if ($Confirm -ne "DELETE") {
    Write-Host "Teardown aborted." -ForegroundColor Yellow
    exit 0
}

Write-Host "`nStep 1: Deleting Cloud Run service..." -ForegroundColor Yellow
gcloud run services delete $ServiceName --region=$Region --project=$ProjectId --quiet

Write-Host "`nStep 2: Deleting Artifact Registry container repository..." -ForegroundColor Yellow
gcloud artifacts repositories delete $ArtifactRepo --location=$Region --project=$ProjectId --quiet

Write-Host "`nStep 3: Deleting Cloud Storage asset bucket..." -ForegroundColor Yellow
gcloud storage rm --recursive "gs://$AssetBucket" 2>$null

Write-Host "`nStep 4: Deleting Secret Manager secret..." -ForegroundColor Yellow
gcloud secrets delete "$ServiceName-config" --project=$ProjectId --quiet

Write-Host "`nStep 5: Removing Service Account..." -ForegroundColor Yellow
gcloud iam service-accounts delete $SaEmail --project=$ProjectId --quiet

Write-Host "`nStep 6: Deleting Monitoring Alert Policies..." -ForegroundColor Yellow
$AlertId = gcloud alpha monitoring policies list --project=$ProjectId --filter="displayName:cafe-companion-5xx-error-rate" --format="value(name)" 2>$null
if ($AlertId) {
    gcloud alpha monitoring policies delete $AlertId --quiet
}

Write-Host "`n==================================================================" -ForegroundColor Green
Write-Host "✅ Teardown complete. All allocated resources have been removed." -ForegroundColor Green
Write-Host "=================================================================="
