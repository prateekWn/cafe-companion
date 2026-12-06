#!/usr/bin/env bash
# ==============================================================================
# The Café Companion — Infrastructure Bootstrap Script
# Idempotent setup script for Google Cloud Platform services.
# Monthly Budget Cap: $3.00 USD (All resources scale to zero or run in Free Tier)
# ==============================================================================

set -euo pipefail

# ------------------------------------------------------------------------------
# Configuration Variables (Override via environment variables if needed)
# ------------------------------------------------------------------------------
# 1. Project ID (must be lowercase)
export PROJECT_ID="${PROJECT_ID:-buildingandexploring}"

# 2. Compute and Storage Region (asia-south1 = Mumbai; us-central1 = Iowa)
export REGION="${REGION:-asia-south1}"

# 3. Application & Resource Names
export APP_NAME="cafe-companion"
export SA_NAME="${APP_NAME}-sa"
export SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
export ARTIFACT_REPO="${APP_NAME}-repo"
export ASSET_BUCKET="${PROJECT_ID}-${APP_NAME}-assets"
export FIRESTORE_LOCATION="${REGION}"
export BUDGET_AMOUNT="3.00USD"

echo "=================================================================="
echo "🚀 Bootstrapping Infrastructure for The Café Companion"
echo "Project:  ${PROJECT_ID}"
echo "Region:   ${REGION}"
echo "Budget:   ${BUDGET_AMOUNT} monthly cap"
echo "=================================================================="

# ------------------------------------------------------------------------------
# Step 1: Set Active Project and Default Region
# ------------------------------------------------------------------------------
# Set active GCP project in gcloud configuration
gcloud config set project "${PROJECT_ID}"

# Set default Cloud Run region in gcloud configuration
gcloud config set run/region "${REGION}"

# ------------------------------------------------------------------------------
# Step 2: Enable Required Google Cloud APIs
# ------------------------------------------------------------------------------
echo "Enabling required Google Cloud APIs..."
# Enable Cloud Run, Firestore, Vertex AI (Gemini), Artifact Registry, Cloud Build, Monitoring, and Budgets APIs
gcloud services enable \
  run.googleapis.com \
  firestore.googleapis.com \
  aiplatform.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com \
  secretmanager.googleapis.com \
  billingbudgets.googleapis.com \
  cloudresourcemanager.googleapis.com \
  --project="${PROJECT_ID}"

# ------------------------------------------------------------------------------
# Step 3: Create Dedicated Least-Privilege Service Account
# ------------------------------------------------------------------------------
echo "Configuring least-privilege Service Account..."
# Create the service account if it does not already exist
if ! gcloud iam service-accounts describe "${SA_EMAIL}" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  # Create service account without admin privileges
  gcloud iam service-accounts create "${SA_NAME}" \
    --display-name="Café Companion App Service Account" \
    --description="Least-privilege runtime identity for Café Companion on Cloud Run" \
    --project="${PROJECT_ID}"
  echo "Created Service Account: ${SA_EMAIL}"
else
  echo "Service Account already exists: ${SA_EMAIL}"
fi

# ------------------------------------------------------------------------------
# Step 4: Grant Least-Privilege IAM Roles
# ------------------------------------------------------------------------------
echo "Applying least-privilege IAM bindings..."
# Grant Vertex AI user role so the app can invoke Gemini 2.5 Flash
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/aiplatform.user" \
  --condition=None \
  --quiet >/dev/null

# Grant Firestore Datastore user role for ephemeral sessions, menu, and consent records
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/datastore.user" \
  --condition=None \
  --quiet >/dev/null

# Grant Cloud Logging writer role to write structured JSON logs within free tier
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/logging.logWriter" \
  --condition=None \
  --quiet >/dev/null

# ------------------------------------------------------------------------------
# Step 5: Provision Cloud Firestore Database (Native Mode)
# ------------------------------------------------------------------------------
echo "Checking Cloud Firestore database..."
# Create Firestore database in Native mode if default database does not exist
if ! gcloud firestore databases list --project="${PROJECT_ID}" --format="value(name)" 2>/dev/null | grep -q "\(default\)"; then
  # Create default Firestore database in Native mode (Free tier: 1GB, 50k reads/day, 20k writes/day)
  gcloud firestore databases create \
    --location="${FIRESTORE_LOCATION}" \
    --type=firestore-native \
    --project="${PROJECT_ID}"
  echo "Created Firestore Native Database in ${FIRESTORE_LOCATION}"
else
  echo "Firestore database already exists."
fi

# ------------------------------------------------------------------------------
# Step 6: Create Artifact Registry Docker Repository
# ------------------------------------------------------------------------------
echo "Checking Artifact Registry repository..."
# Create Docker repository in Artifact Registry if not already present
if ! gcloud artifacts repositories describe "${ARTIFACT_REPO}" --location="${REGION}" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  # Create standard Docker container repository (Free tier: 0.5 GB/month storage)
  gcloud artifacts repositories create "${ARTIFACT_REPO}" \
    --repository-format=docker \
    --location="${REGION}" \
    --description="Container images for The Café Companion" \
    --project="${PROJECT_ID}"
  echo "Created Artifact Registry repository: ${ARTIFACT_REPO}"
else
  echo "Artifact Registry repository already exists."
fi

# ------------------------------------------------------------------------------
# Step 7: Create Cloud Storage Bucket (Optional Assets / Fallback)
# ------------------------------------------------------------------------------
echo "Checking Cloud Storage asset bucket..."
# Create Cloud Storage bucket with uniform bucket-level access if not present
if ! gcloud storage buckets describe "gs://${ASSET_BUCKET}" >/dev/null 2>&1; then
  # Create single-region Cloud Storage bucket with uniform bucket-level access
  gcloud storage buckets create "gs://${ASSET_BUCKET}" \
    --location="${REGION}" \
    --uniform-bucket-level-access \
    --project="${PROJECT_ID}"
  echo "Created Cloud Storage bucket: gs://${ASSET_BUCKET}"
else
  echo "Storage bucket already exists: gs://${ASSET_BUCKET}"
fi

# ------------------------------------------------------------------------------
# Step 8: Initialize Secret Manager Placeholder (No Secrets in Code)
# ------------------------------------------------------------------------------
echo "Checking Secret Manager..."
# Create placeholder secret for optional third-party integrations (e.g., custom API keys if needed)
if ! gcloud secrets describe "${APP_NAME}-config" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  # Create secret in Secret Manager (Free tier: 6 active secret versions)
  gcloud secrets create "${APP_NAME}-config" \
    --replication-policy="automatic" \
    --project="${PROJECT_ID}"
  # Grant service account access to read this secret
  gcloud secrets add-iam-policy-binding "${APP_NAME}-config" \
    --member="serviceAccount:${SA_EMAIL}" \
    --role="roles/secretmanager.secretAccessor" \
    --project="${PROJECT_ID}" \
    --quiet >/dev/null
  echo "Created Secret Manager configuration secret."
else
  echo "Secret Manager configuration already exists."
fi

# ------------------------------------------------------------------------------
# Step 9: Configure Monthly Budget Alert ($3.00 Hard Cap)
# ------------------------------------------------------------------------------
echo "Checking Billing Account for Budget Alert configuration..."
# Query the billing account linked to the project
BILLING_ACCOUNT=$(gcloud billing projects describe "${PROJECT_ID}" --format="value(billingAccountName)" 2>/dev/null || echo "")

if [ -n "${BILLING_ACCOUNT}" ]; then
  echo "Linked Billing Account: ${BILLING_ACCOUNT}"
  # Note: Budget creation requires billing account administrative permissions
  # Create budget with threshold alerts at 50% ($1.50), 90% ($2.70), and 100% ($3.00)
  echo "To set up or verify budget alerts via CLI, run:"
  echo "  gcloud billing budgets create --billing-account=${BILLING_ACCOUNT##*/} \\"
  echo "    --display-name=\"${APP_NAME}-budget-cap\" \\"
  echo "    --budget-amount=${BUDGET_AMOUNT} \\"
  echo "    --threshold-rule=percent=0.5 \\"
  echo "    --threshold-rule=percent=0.9 \\"
  echo "    --threshold-rule=percent=1.0 \\"
  echo "    --filter-projects=projects/${PROJECT_ID}"
else
  echo "Notice: Could not automatically detect billing account ID. Set budget alerts manually at https://console.cloud.google.com/billing/budgets"
fi

echo "=================================================================="
echo "✅ Infrastructure bootstrap complete!"
echo "Service Account:     ${SA_EMAIL}"
echo "Artifact Registry:   ${REGION}-docker.pkg.dev/${PROJECT_ID}/${ARTIFACT_REPO}"
echo "Firestore:           (default) [Native Mode in ${FIRESTORE_LOCATION}]"
echo "Asset Bucket:        gs://${ASSET_BUCKET}"
echo "=================================================================="
