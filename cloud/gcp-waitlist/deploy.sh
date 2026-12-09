#!/usr/bin/env bash
set -euo pipefail

# CoTerm-1 Zero-Domain, $0 Always-Free GCP Deployment Script
# Run inside GCP Cloud Shell (https://shell.cloud.google.com):
#   git clone https://github.com/ghkjgod/CoTerm-1.git && cd CoTerm-1/cloud/gcp-waitlist
#   PROJECT_ID="your-gcp-project-id" bash deploy.sh

PROJECT_ID="${PROJECT_ID:-$(gcloud config get-value project 2>/dev/null || true)}"
REGION="${REGION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-coterm-waitlist}"
SECRET_NAME="${SECRET_NAME:-coterm-waitlist-admin-token}"
ALLOWED_ORIGINS="${ALLOWED_ORIGINS:-https://ghkjgod.github.io}"

if [[ -z "${PROJECT_ID}" || "${PROJECT_ID}" == "(unset)" ]]; then
  echo "ERROR: Set PROJECT_ID first, e.g.:"
  echo "  PROJECT_ID=my-coterm-project bash deploy.sh"
  exit 1
fi

echo "==> Using GCP Project: ${PROJECT_ID} (region: ${REGION})"
gcloud config set project "${PROJECT_ID}"

echo "==> Enabling required GCP APIs (Cloud Run, Cloud Build, Artifact Registry, Firestore, Secret Manager)..."
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  firestore.googleapis.com \
  secretmanager.googleapis.com

echo "==> Ensuring Firestore Native database exists (Free Tier eligible in nam5 / us-central1)..."
if ! gcloud firestore databases describe --database="(default)" >/dev/null 2>&1; then
  gcloud firestore databases create --database="(default)" --location="${REGION}" --type=firestore-native
else
  echo "    Firestore (default) already exists."
fi

echo "==> Ensuring Admin CSV export token exists in Secret Manager..."
if ! gcloud secrets describe "${SECRET_NAME}" >/dev/null 2>&1; then
  TOKEN="$(openssl rand -hex 24)"
  printf '%s' "${TOKEN}" | gcloud secrets create "${SECRET_NAME}" --replication-policy="automatic" --data-file=-
  echo "    Created secret ${SECRET_NAME}."
else
  echo "    Secret ${SECRET_NAME} already exists."
fi

PROJECT_NUMBER="$(gcloud projects describe "${PROJECT_ID}" --format='value(projectNumber)')"
COMPUTE_SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"

echo "==> Granting Cloud Run runtime service account Firestore & Secret Manager access..."
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${COMPUTE_SA}" \
  --role="roles/datastore.user" >/dev/null
gcloud secrets add-iam-policy-binding "${SECRET_NAME}" \
  --member="serviceAccount:${COMPUTE_SA}" \
  --role="roles/secretmanager.secretAccessor" >/dev/null

echo "==> Deploying Cloud Run service '${SERVICE_NAME}' (min-instances=0, Free Tier friendly)..."
gcloud run deploy "${SERVICE_NAME}" \
  --source . \
  --region "${REGION}" \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 3 \
  --memory 256Mi \
  --cpu 1 \
  --set-env-vars "ALLOWED_ORIGINS=${ALLOWED_ORIGINS},FIRESTORE_COLLECTION=coterm1_waitlist" \
  --set-secrets "ADMIN_EXPORT_TOKEN=${SECRET_NAME}:latest"

SERVICE_URL="$(gcloud run services describe "${SERVICE_NAME}" --region "${REGION}" --format='value(status.url)')"
echo ""
echo "=================================================================="
echo "SUCCESS! Cloud Run Waitlist API is live:"
echo "  API URL:     ${SERVICE_URL}"
echo "  Health:      ${SERVICE_URL}/api/health"
echo "  Subscribe:   POST ${SERVICE_URL}/api/subscribe"
echo ""
echo "Next steps:"
echo "  1) Optional zero-domain branded frontend (https://${PROJECT_ID}.web.app):"
echo "     npx firebase-tools deploy --only hosting --project ${PROJECT_ID}"
echo "  2) Or paste API URL into docs/index.html (COTERM_WAITLIST_API) for GitHub Pages."
echo "  3) Export subscriber CSV anytime:"
echo "     TOKEN=\$(gcloud secrets versions access latest --secret=${SECRET_NAME})"
echo "     curl -H \"Authorization: Bearer \$TOKEN\" ${SERVICE_URL}/api/export.csv -o waitlist.csv"
echo "=================================================================="
