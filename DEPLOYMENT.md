# LinguaM – Deployment Guide

## 🚀 Quick Deploy with Docker Compose

### Prerequisites
- **Docker Desktop** for Windows — [Download here](https://www.docker.com/products/docker-desktop/)
- **8 GB RAM** minimum (Ollama + models need memory)
- **20 GB disk space** (for Docker images + Ollama models)

---

## Option 1: One-Click Deploy (Windows)

After installing Docker Desktop, simply double-click `deploy.bat` or run:
```
.\deploy.bat
```

---

## Option 2: Manual Docker Compose

```bash
# Build and start all 4 services in background
docker compose up -d --build

# Watch logs (Ctrl+C to exit)
docker compose logs -f

# Check status
docker compose ps
```

---

## Services & Ports

| Service     | URL                          | Description              |
|-------------|------------------------------|--------------------------|
| 🌐 Frontend  | http://localhost             | React UI (via Nginx)     |
| 🔧 Backend   | http://localhost:5000        | Flask API                |
| 🤖 Ollama    | http://localhost:11434       | Local LLM server         |
| 🗄️ ChromaDB  | http://localhost:8000        | Vector database          |

---

## First-Time Setup Notes

1. **Ollama model download**: On first start, Ollama pulls `gemma3:1b`, `qwen2.5:1.5b`, `llama3.2:1b`. This takes ~10–20 min depending on internet speed.
2. **Health checks**: The backend waits for Ollama and ChromaDB to be healthy before starting.
3. **Data persistence**: All data (models, vector DB, SQLite, audio) is stored in named Docker volumes and survives restarts.

---

## Useful Commands

```bash
# Stop everything
docker compose down

# Stop and remove all data (fresh start)
docker compose down -v

# Restart a single service
docker compose restart backend

# View backend logs only
docker compose logs -f backend

# Run database migrations (if needed)
docker compose exec backend python -c "from backend.models import db; from backend.app import create_app; app=create_app(); app.app_context().push(); db.create_all()"
```

---

## Running Without Docker (Development)

If Docker isn't available, run the 3 components manually:

### Terminal 1 — Backend
```bash
cd linguam
.\backend\venv\Scripts\python -m backend.app
```

### Terminal 2 — Frontend
```bash
cd linguam\frontend
npm run dev
```

### Terminal 3 — Ollama (must be installed separately)
```bash
ollama serve
```

Access at: **http://localhost:5173**
