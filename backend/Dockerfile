FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy entire project so `from backend.xxx` imports resolve correctly
COPY backend/ ./backend/
COPY datasets/ ./datasets/
COPY vector_db/ ./vector_db/

# Create runtime folders
RUN mkdir -p /app/data /app/datasets /app/vector_db /app/backend/static/audio

# Add an __init__.py at the top level if missing so backend is a package
RUN touch /app/__init__.py

ENV FLASK_APP=backend/app.py
ENV FLASK_ENV=production
ENV PORT=5000
ENV PYTHONPATH=/app

EXPOSE 5000

CMD ["python", "-m", "backend.app"]
