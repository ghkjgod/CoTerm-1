#!/usr/bin/env bash
set -euo pipefail

# CoTerm-1 P0 + P1 GCP Deployment Script (Cloud Run + Firestore + Vertex AI + Firebase Hosting)
# Run inside GCP Cloud Shell (https://shell.cloud.google.com):
#   PROJECT_ID="your-gcp-project-id" bash deploy.sh

PROJECT_ID="${PROJECT_ID:-$(gcloud config get-value project 2>/dev/null || true)}"
REGION="${REGION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-coterm-waitlist}"
SECRET_NAME="${SECRET_NAME:-coterm-waitlist-admin-token}"
ALLOWED_ORIGINS="${ALLOWED_ORIGINS:-https://ghkjgod.github.io}"
VERTEX_MODEL="${VERTEX_MODEL:-gemini-3-flash-preview}"
VERTEX_LOCATION="${VERTEX_LOCATION:-global}"
VERTEX_THINKING_LEVEL="${VERTEX_THINKING_LEVEL:-MINIMAL}"
VERTEX_FALLBACK_MODEL="${VERTEX_FALLBACK_MODEL:-gemini-2.5-flash}"
VERTEX_FALLBACK_LOCATION="${VERTEX_FALLBACK_LOCATION:-global}"
DAILY_DEMO_CAP="${DAILY_DEMO_CAP:-1500}"

if [[ -z "${PROJECT_ID}" || "${PROJECT_ID}" == "(unset)" ]]; then
  echo "ERROR: Set PROJECT_ID first, e.g.:"
  echo "  PROJECT_ID=my-coterm-project bash deploy.sh"
  exit 1
fi

echo "==> Using GCP Project: ${PROJECT_ID} (region: ${REGION})"
gcloud config set project "${PROJECT_ID}"

echo "==> Enabling required GCP APIs (Cloud Run, Cloud Build, Artifact Registry, Firestore, Secret Manager, Vertex AI, Firebase Hosting)..."
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  firestore.googleapis.com \
  secretmanager.googleapis.com \
  aiplatform.googleapis.com \
  firebase.googleapis.com \
  firebasehosting.googleapis.com

echo "==> Ensuring Firestore Native database exists..."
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

echo "==> Granting Cloud Run runtime service account Firestore, Secret Manager, and Vertex AI access..."
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${COMPUTE_SA}" \
  --role="roles/cloudbuild.builds.builder" >/dev/null
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${COMPUTE_SA}" \
  --role="roles/datastore.user" >/dev/null
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${COMPUTE_SA}" \
  --role="roles/aiplatform.user" >/dev/null
gcloud secrets add-iam-policy-binding "${SECRET_NAME}" \
  --member="serviceAccount:${COMPUTE_SA}" \
  --role="roles/secretmanager.secretAccessor" >/dev/null

echo "==> Deploying Cloud Run service '${SERVICE_NAME}' (P0 waitlist + P1 Vertex AI demo, min-instances=0)..."
gcloud run deploy "${SERVICE_NAME}" \
  --source . \
  --region "${REGION}" \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 3 \
  --memory 256Mi \
  --cpu 1 \
  --set-env-vars "ALLOWED_ORIGINS=${ALLOWED_ORIGINS},FIRESTORE_COLLECTION=coterm1_waitlist,GCP_PROJECT=${PROJECT_ID},GCP_REGION=${REGION},VERTEX_MODEL=${VERTEX_MODEL},VERTEX_LOCATION=${VERTEX_LOCATION},VERTEX_THINKING_LEVEL=${VERTEX_THINKING_LEVEL},VERTEX_FALLBACK_MODEL=${VERTEX_FALLBACK_MODEL},VERTEX_FALLBACK_LOCATION=${VERTEX_FALLBACK_LOCATION},DAILY_DEMO_CAP=${DAILY_DEMO_CAP}" \
  --set-secrets "ADMIN_EXPORT_TOKEN=${SECRET_NAME}:latest"

SERVICE_URL="$(gcloud run services describe "${SERVICE_NAME}" --region "${REGION}" --format='value(status.url)')"
echo ""
echo "=================================================================="
echo "P0 + P1 CLOUD RUN DEPLOYED!"
echo "  API URL:     ${SERVICE_URL}"
echo "  Health:      ${SERVICE_URL}/api/health"
echo "  Subscribe:   POST ${SERVICE_URL}/api/subscribe"
echo "  Live Demo:   POST ${SERVICE_URL}/api/demo-ai"
echo "=================================================================="
