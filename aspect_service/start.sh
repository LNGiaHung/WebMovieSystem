#!/bin/bash
# Script để start service

echo "🚀 Starting Aspect Extraction Service..."

# Kiểm tra model file
if [ ! -f "full_model_pipeline.pt" ]; then
    echo "⚠️  Model file not found. Looking for it..."
    if [ -f "../full_model_pipeline.pt" ]; then
        echo "✅ Found model in parent directory, copying..."
        cp ../full_model_pipeline.pt .
    else
        echo "❌ Model file not found. Please ensure full_model_pipeline.pt exists."
        exit 1
    fi
fi

# Start service
echo "✅ Starting service on port ${PORT:-8000}..."
uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}

