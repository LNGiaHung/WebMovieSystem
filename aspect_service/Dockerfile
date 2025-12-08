FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Model file sẽ được mount qua volume trong docker-compose
# Hoặc copy từ parent directory khi build:
# COPY full_model_pipeline.pt ./full_model_pipeline.pt

# Expose port
EXPOSE 8000

# Environment variables
ENV PORT=8000
ENV MODEL_PATH=full_model_pipeline.pt

# Run the application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

