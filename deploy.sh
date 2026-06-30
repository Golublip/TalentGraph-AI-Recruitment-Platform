#!/bin/bash
# TalentGraph AI — Deployment Script

echo "===================================================="
echo "TalentGraph AI — Deploying Services"
echo "===================================================="

# Step 1: Check if Docker is installed
if ! command -v docker &> /dev/null
then
    echo "Error: docker is not installed or not in PATH."
    exit 1
fi

if ! command -v docker-compose &> /dev/null
then
    echo "Warning: docker-compose is not installed. Will try to build locally using Dockerfile..."
    # Local docker build
    docker build -t talentgraph-ai:latest .
    echo "Running container locally on port 8501..."
    docker run -p 8501:8501 talentgraph-ai:latest
else
    echo "Building and starting container services via Docker Compose..."
    docker-compose up --build -d
    echo "FastAPI API online at: http://localhost:8000"
    echo "Streamlit Recruiter Dashboard online at: http://localhost:8501"
fi

echo "Deployment complete."
