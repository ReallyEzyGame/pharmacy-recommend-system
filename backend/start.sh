#!/bin/bash
# Exit immediately if any command fails
set -e

echo "Starting database seeding process..."
python preprocess.py

echo "Starting FastAPI server..."
uvicorn main:app --host 0.0.0.0 --port 8001