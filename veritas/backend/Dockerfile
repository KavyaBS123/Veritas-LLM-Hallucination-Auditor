FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for build and runtime
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python requirements
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download spaCy model for inference speed
RUN python -m spacy download en_core_web_sm

# Copy the application code
COPY . .

# Expose port
EXPOSE 8000

# Start the FastAPI server using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
