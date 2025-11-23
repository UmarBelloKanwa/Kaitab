#!/bin/bash

# --- Configuration ---
ENV_FILE="./.gcp.env"

# Check if the .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "ERROR: .env file not found at $ENV_FILE. Aborting deployment."
    exit 1
fi

# 1. Load variables from .env file into the current shell
echo "Reading configuration from ${ENV_FILE}..."

# set -o allexport: tells bash to automatically export all subsequent variable assignments
set -o allexport
source "$ENV_FILE"
set +o allexport # Turn off automatic export

# --- Script Logic ---
# Use the variables loaded from the .env file for deployment configuration.
SERVICE_NAME="${CLOUD_SERVICE_NAME}" 
REGION="${CLOUD_REGION}"
PROJECT_ID="${CLOUD_PROJECT_ID}"
IMAGE_REPO="cloud-run-source-deploy" 
IMAGE_TAG="latest"

# Full image path
IMAGE_PATH="${REGION}-docker.pkg.dev/${PROJECT_ID}/${IMAGE_REPO}/${SERVICE_NAME}:${IMAGE_TAG}"

echo "Starting Cloud Run Deployment for Service: ${SERVICE_NAME} in Region: ${REGION}"
echo "Using Image: ${IMAGE_PATH}"
echo "--------------------------------------------------------"

# 2. Authenticate, Build, and Push the Container Image (The necessary steps added)
echo "1. Configuring Docker authentication for Artifact Registry..."
# Authenticate Docker client to the regional Artifact Registry host
gcloud auth configure-docker "${REGION}-docker.pkg.dev"
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to configure Docker authentication."
    exit 1
fi
echo "Docker authentication configured."

echo "2. Building and pushing the new container image..."
# Build the Docker image, tagging it with the full repository path
docker build -t "${IMAGE_PATH}" .
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to build Docker image."
    exit 1
fi
# Push the newly built image to Artifact Registry
docker push "${IMAGE_PATH}"
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to push Docker image."
    exit 1
fi
echo "Image successfully built and pushed."
echo "--------------------------------------------------------"


# 3. Deploy to Cloud Run
echo "3. Deploying new revision to Cloud Run..."

gcloud run deploy "${SERVICE_NAME}" \
    --image "${IMAGE_PATH}" \
    --region "${REGION}" \
    --platform managed \
    --allow-unauthenticated \
    --env-vars-file="${ENV_FILE}" # Sends ALL variables from the .env file to the container
    
if [ $? -ne 0 ]; then
    echo "ERROR: Cloud Run deployment failed."
    exit 1
fi

echo "--------------------------------------------------------"
echo "Deployment Successful!"
echo "Service URL: $(gcloud run services describe "${SERVICE_NAME}" --region "${REGION}" --format='value(status.url)')"