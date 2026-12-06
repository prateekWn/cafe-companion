#!/usr/bin/env bash
# ==============================================================================
# The Café Companion — Teardown & Resource Decommissioning Script
# Safely removes all deployed resources to avoid ongoing charges.
# ==============================================================================

set -euo pipefail

export PROJECT_ID="${PROJECT_ID:-buildingandexploring}"
export REGION="${REGION:-asia-south1}"
export SERVICE_NAME="cafe-companion"
export ARTIFACT_REPO="cafe-companion-repo"
export SA_NAME="${SERVICE_NAME}-sa"
export SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
export ASSET_BUCKET="${PROJECT_ID}-${SERVICE_NAME}-assets"

echo "=================================================================="
echo "⚠️  WARNING: You are about to TEAR DOWN all Café Companion resources"
echo "Project: ${PROJECT_ID}"
echo "Region:  ${REGION}"
echo "=================================================================="
read -p "Type 'DELETE' to confirm complete teardown: " CONFIRM

if [ "${CONFIRM}" != "DELETE" ]; then
  echo "Teardown aborted."
  exit 0
fi

echo "Step 1: Deleting Cloud Run service..."
gcloud run services delete "${SERVICE_NAME}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --quiet || echo "Cloud Run service not found."

echo "Step 2: Deleting Artifact Registry container repository..."
gcloud artifacts repositories delete "${ARTIFACT_REPO}" \
  --location="${REGION}" \
  --project="${PROJECT_ID}" \
  --quiet || echo "Artifact Registry repository not found."

echo "Step 3: Deleting Cloud Storage asset bucket..."
gcloud storage rm --recursive "gs://${ASSET_BUCKET}" 2>/dev/null || echo "Storage bucket not found."

echo "Step 4: Deleting Secret Manager secret..."
gcloud secrets delete "${SERVICE_NAME}-config" \
  --project="${PROJECT_ID}" \
  --quiet || echo "Secret not found."

echo "Step 5: Removing Service Account and IAM bindings..."
gcloud iam service-accounts delete "${SA_EMAIL}" \
  --project="${PROJECT_ID}" \
  --quiet || echo "Service account not found."

echo "Step 6: Deleting Cloud Monitoring Alert Policies..."
ALERT_ID=$(gcloud alpha monitoring policies list \
  --project="${PROJECT_ID}" \
  --filter="displayName:cafe-companion-5xx-error-rate" \
  --format="value(name)" 2>/dev/null || echo "")

if [ -n "${ALERT_ID}" ]; then
  gcloud alpha monitoring policies delete "${ALERT_ID}" --quiet || echo "Alert policy already removed."
fi

echo "=================================================================="
echo "✅ Teardown complete. All allocated resources have been removed."
echo "=================================================================="
