#!/usr/bin/env bash
# ==============================================================================
# The Café Companion — Deployment Script for Cloud Run
# Builds container using Cloud Build and deploys to Cloud Run with scale-to-zero.
# ==============================================================================

set -euo pipefail

# Configuration
export PROJECT_ID="${PROJECT_ID:-buildingandexploring}"
export REGION="${REGION:-asia-south1}"
export SERVICE_NAME="cafe-companion"
export ARTIFACT_REPO="cafe-companion-repo"
export SA_NAME="${SERVICE_NAME}-sa"
export SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
export IMAGE_TAG="${REGION}-docker.pkg.dev/${PROJECT_ID}/${ARTIFACT_REPO}/${SERVICE_NAME}:latest"

echo "=================================================================="
echo "🚀 Building and Deploying The Café Companion to Cloud Run"
echo "Project:  ${PROJECT_ID}"
echo "Region:   ${REGION}"
echo "Service:  ${SERVICE_NAME}"
echo "Image:    ${IMAGE_TAG}"
echo "Identity: ${SA_EMAIL}"
echo "=================================================================="

# 1. Build and push container using Google Cloud Build
echo "Step 1: Submitting build to Cloud Build..."
gcloud builds submit \
  --tag "${IMAGE_TAG}" \
  --project="${PROJECT_ID}" \
  .

# 2. Deploy container to Cloud Run
echo "Step 2: Deploying container to Cloud Run..."
gcloud run deploy "${SERVICE_NAME}" \
  --image="${IMAGE_TAG}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --service-account="${SA_EMAIL}" \
  --allow-unauthenticated \
  --min-instances=0 \
  --max-instances=2 \
  --cpu=1 \
  --memory=512Mi \
  --concurrency=80 \
  --port=8080 \
  --timeout=60s \
  --set-env-vars="PROJECT_ID=${PROJECT_ID},REGION=${REGION},GEMINI_MODEL=gemini-2.5-flash,APP_ENV=production" \
  --quiet

# 3. Retrieve and print public service URL
SERVICE_URL=$(gcloud run services describe "${SERVICE_NAME}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --format="value(status.url)")

echo "=================================================================="
echo "✅ Deployment Successful!"
echo "Public URL: ${SERVICE_URL}"
echo "=================================================================="

# 4. Live Smoke Test
echo "Running live smoke verification..."
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "${SERVICE_URL}/healthz")
if [ "${HTTP_STATUS}" -eq 200 ]; then
  echo "✅ Live health check passed (HTTP 200) at ${SERVICE_URL}/healthz"
else
  echo "⚠️ Health check returned HTTP ${HTTP_STATUS}"
fi
