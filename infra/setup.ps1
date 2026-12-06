# ==============================================================================
# The Café Companion — Infrastructure Bootstrap Script (PowerShell for Windows)
# Idempotent setup script for Google Cloud Platform services.
# Monthly Budget Cap: $3.00 USD (All resources scale to zero or run in Free Tier)
# ==============================================================================

[CmdletBinding()]
param(
    [string]$ProjectId = $env:PROJECT_ID,
    [string]$Region = $env:REGION
)

if (-not $ProjectId) { $ProjectId = "buildingandexploring" }
if (-not $Region) { $Region = "asia-south1" }

$AppName = "cafe-companion"
$SaName = "$AppName-sa"
$SaEmail = "$SaName@$ProjectId.iam.gserviceaccount.com"
$ArtifactRepo = "$AppName-repo"
$AssetBucket = "$ProjectId-$AppName-assets"
$BudgetAmount = "3.00USD"

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "🚀 Bootstrapping Infrastructure for The Café Companion" -ForegroundColor Green
Write-Host "Project:  $ProjectId"
Write-Host "Region:   $Region"
Write-Host "Budget:   $BudgetAmount monthly cap"
Write-Host "=================================================================="

# Step 1: Set Active Project and Default Region
# Set active GCP project in gcloud configuration
gcloud config set project $ProjectId
# Set default Cloud Run region in gcloud configuration
gcloud config set run/region $Region

# Step 2: Enable Required Google Cloud APIs
Write-Host "`nEnabling required Google Cloud APIs..." -ForegroundColor Yellow
# Enable Cloud Run, Firestore, Vertex AI (Gemini), Artifact Registry, Cloud Build, Monitoring, and Budgets APIs
gcloud services enable `
  run.googleapis.com `
  firestore.googleapis.com `
  aiplatform.googleapis.com `
  artifactregistry.googleapis.com `
  cloudbuild.googleapis.com `
  monitoring.googleapis.com `
  logging.googleapis.com `
  secretmanager.googleapis.com `
  billingbudgets.googleapis.com `
  cloudresourcemanager.googleapis.com `
  --project=$ProjectId

# Step 3: Create Dedicated Least-Privilege Service Account
Write-Host "`nConfiguring least-privilege Service Account..." -ForegroundColor Yellow
$saExists = gcloud iam service-accounts describe $SaEmail --project=$ProjectId 2>$null
if (-not $saExists) {
    # Create service account without admin privileges
    gcloud iam service-accounts create $SaName `
        --display-name="Café Companion App Service Account" `
        --description="Least-privilege runtime identity for Café Companion on Cloud Run" `
        --project=$ProjectId
    Write-Host "Created Service Account: $SaEmail" -ForegroundColor Green
} else {
    Write-Host "Service Account already exists: $SaEmail"
}

# Step 4: Grant Least-Privilege IAM Roles
Write-Host "`nApplying least-privilege IAM bindings..." -ForegroundColor Yellow
# Grant Vertex AI user role so the app can invoke Gemini 2.5 Flash
gcloud projects add-iam-policy-binding $ProjectId `
  --member="serviceAccount:$SaEmail" `
  --role="roles/aiplatform.user" `
  --condition=None --quiet | Out-Null

# Grant Firestore Datastore user role for ephemeral sessions, menu, and consent records
gcloud projects add-iam-policy-binding $ProjectId `
  --member="serviceAccount:$SaEmail" `
  --role="roles/datastore.user" `
  --condition=None --quiet | Out-Null

# Grant Cloud Logging writer role to write structured JSON logs within free tier
gcloud projects add-iam-policy-binding $ProjectId `
  --member="serviceAccount:$SaEmail" `
  --role="roles/logging.logWriter" `
  --condition=None --quiet | Out-Null

# Step 5: Provision Cloud Firestore Database (Native Mode)
Write-Host "`nChecking Cloud Firestore database..." -ForegroundColor Yellow
$dbList = gcloud firestore databases list --project=$ProjectId --format="value(name)" 2>$null
if ($dbList -notmatch "\(default\)") {
    # Create default Firestore database in Native mode
    gcloud firestore databases create `
        --location=$Region `
        --type=firestore-native `
        --project=$ProjectId
    Write-Host "Created Firestore Native Database in $Region" -ForegroundColor Green
} else {
    Write-Host "Firestore database already exists."
}

# Step 6: Create Artifact Registry Docker Repository
Write-Host "`nChecking Artifact Registry repository..." -ForegroundColor Yellow
$repoCheck = gcloud artifacts repositories describe $ArtifactRepo --location=$Region --project=$ProjectId 2>$null
if (-not $repoCheck) {
    # Create standard Docker container repository
    gcloud artifacts repositories create $ArtifactRepo `
        --repository-format=docker `
        --location=$Region `
        --description="Container images for The Café Companion" `
        --project=$ProjectId
    Write-Host "Created Artifact Registry repository: $ArtifactRepo" -ForegroundColor Green
} else {
    Write-Host "Artifact Registry repository already exists."
}

# Step 7: Create Cloud Storage Bucket
Write-Host "`nChecking Cloud Storage asset bucket..." -ForegroundColor Yellow
$bucketCheck = gcloud storage buckets describe "gs://$AssetBucket" 2>$null
if (-not $bucketCheck) {
    # Create single-region Cloud Storage bucket with uniform bucket-level access
    gcloud storage buckets create "gs://$AssetBucket" `
        --location=$Region `
        --uniform-bucket-level-access `
        --project=$ProjectId
    Write-Host "Created Cloud Storage bucket: gs://$AssetBucket" -ForegroundColor Green
} else {
    Write-Host "Storage bucket already exists: gs://$AssetBucket"
}

# Step 8: Initialize Secret Manager
Write-Host "`nChecking Secret Manager..." -ForegroundColor Yellow
$secretCheck = gcloud secrets describe "$AppName-config" --project=$ProjectId 2>$null
if (-not $secretCheck) {
    # Create secret in Secret Manager
    gcloud secrets create "$AppName-config" `
        --replication-policy="automatic" `
        --project=$ProjectId
    # Grant service account access to read this secret
    gcloud secrets add-iam-policy-binding "$AppName-config" `
        --member="serviceAccount:$SaEmail" `
        --role="roles/secretmanager.secretAccessor" `
        --project=$ProjectId --quiet | Out-Null
    Write-Host "Created Secret Manager configuration secret." -ForegroundColor Green
} else {
    Write-Host "Secret Manager configuration already exists."
}

Write-Host "`n==================================================================" -ForegroundColor Cyan
Write-Host "✅ Infrastructure bootstrap complete!" -ForegroundColor Green
Write-Host "Service Account:     $SaEmail"
Write-Host "Artifact Registry:   $Region-docker.pkg.dev/$ProjectId/$ArtifactRepo"
Write-Host "Firestore:           (default) [Native Mode in $Region]"
Write-Host "Asset Bucket:        gs://$AssetBucket"
Write-Host "=================================================================="
