FROM python:3.12-slim as base

# Install system dependencies for audio, OpenCV, and ML libraries
RUN apt-get update && apt-get install -y \
    libasound2-dev \
    libportaudio2 \
    libsndfile1 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libglib2.0-dev \
    gcc \
    g++ \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
