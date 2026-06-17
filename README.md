# LinguaM - AI-Powered Indian Language to Malayalam Translation Platform

LinguaM is an enterprise-grade translation intelligence platform engineered to translate Indian regional languages into natural, context-aware Malayalam. It leverages local Retrieval-Augmented Generation (RAG), local LLMs via Ollama, and local Vector Databases (ChromaDB) to run 100% offline, guaranteeing complete data privacy.

---

## Technical Stack & Architecture

### Backend Services
- **Flask (Blueprint Architecture)**: Modular design with separated routes for authorization, translation, dataset ingestion, feedbacks, and dashboard analytics.
- **SQLAlchemy ORM**: Clean data schemas and migrations for Users, Translation Memory history, Datasets, and Feedback ratings.
- **JWT (JSON Web Tokens)**: Role-Based Access Control (RBAC) separating administrative tasks from standard translators and users.
- **Fallback Simulation Modality**: A custom-designed mock module runs if Ollama or ChromaDB services are offline, allowing instant interface testing out-of-the-box.

### AI & Vector DB Integration
- **Ollama Client Integration**: Direct local LLM bindings (Gemma 3, Llama 3.1, Qwen 2.5, Mistral) for context-injected Malayalam text synthesis.
- **ChromaDB Client Wrapper**: Dual-mode vector store. Integrates with persistent ChromaDB nodes or falls back to an in-memory cosine-similarity matrix written in pure Python if ChromaDB packages are missing.
- **Script Detector**: High-precision Unicode analyzer identifying Indian scripts (Dravidian, Devanagari, Gurmukhi, Arabic, Latin) offline.
- **Speech AI Services**: Dual Malayalam Text-to-Speech (gTTS/pyttsx3) and Speech-to-Text translation pipeline.

### Frontend Interface
- **Vite + React + TypeScript**: Fully typed client-side application.
- **Tailwind CSS & Glassmorphism Design**: High-end visuals inspired by Notion, Apple, and OpenAI. Uses dark/light mode toggle structures.
- **Recharts Data Visualization**: Interactive telemetry widgets showing translation requests frequency, language breakdown charts, and average confidence levels.

---

## Directory Layout
```
linguam/
├── backend/
│   ├── routes/              # Flask Blueprints (auth, translation, feedback, etc.)
│   ├── services/            # AI, RAG, and Speech engine adapters
│   ├── static/audio/        # Synthesized TTS WAV audio outputs
│   ├── tests/               # Backend Python unit test suites
│   ├── app.py               # Application entry point
│   ├── config.py            # SQLite/Postgre, JWT, and upload configs
│   ├── models.py            # SQLAlchemy database models
│   ├── requirements.txt     # Python pip dependencies list
│   └── Dockerfile           # Backend container instructions
│
├── frontend/
│   ├── src/
│   │   ├── pages/           # Pages (Landing, Auth, Translator, Dashboards)
│   │   ├── App.tsx          # Root router & theme provider
│   │   ├── index.css        # Tailwind imports & CSS theme system
│   │   └── main.tsx         # Vite DOM mount point
│   ├── index.html           # Main entry optimized for SEO metadata
│   ├── tailwind.config.js   # Tailwind theme configurations
│   ├── postcss.config.js    # PostCSS configs
│   ├── nginx.conf           # Reverse proxy rule sets
│   └── Dockerfile           # Frontend multi-stage build instructions
│
├── docker-compose.yml       # Orchestrates app, postgres, and ChromaDB
└── README.md                # General manual
```

---

## Installation & Setup

### Docker Compose Quickstart (Recommended)
To boot the complete containerized environment (Postgres DB, ChromaDB, Backend API, and Frontend proxy):
```bash
docker-compose up --build
```
Once built, access the landing page at `http://localhost`. Requests to `http://localhost/api/*` are reverse-proxied to the backend automatically.

> [!NOTE]
> Make sure your host machine is running Ollama at `http://localhost:11434`. The backend container talks to it via `host.docker.internal`.

### Standard Local Developer Run
If you want to run the platform on your host without Docker:

#### 1. Start the Flask Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate      # On Windows
pip install -r requirements.txt
python app.py
```
This boots the API server at `http://localhost:5000` and initializes a local SQLite database file `linguam.db` inside the backend directory.

#### 2. Start the React Frontend
```bash
cd frontend
npm install
npm run dev
```
This boots the React developer server (typically at `http://localhost:5173`). In the browser, you can register new users, configure settings, upload corpus datasets, and begin translating immediately.
