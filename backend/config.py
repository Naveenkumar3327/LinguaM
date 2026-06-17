import os
from datetime import timedelta

class Config:
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'linguam-super-secret-key-1293847293')
    
    # JWT Settings
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'linguam-jwt-secret-key-4920384710')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Database Settings: Use PostgreSQL if specified, otherwise fall back to SQLite inside the project directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DEFAULT_DB_PATH = os.path.join(BASE_DIR, 'linguam.db')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 
        f'sqlite:///{DEFAULT_DB_PATH}'
    ).replace('postgres://', 'postgresql://') # Handing standard heroku/docker postgres prefix
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Ollama Settings
    OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
    
    # Vector Database (ChromaDB) Settings
    CHROMADB_PERSIST_DIR = os.environ.get(
        'CHROMADB_PERSIST_DIR',
        os.path.join(os.path.dirname(BASE_DIR), 'vector_db')
    )
    
    # Upload Settings
    UPLOAD_FOLDER = os.environ.get(
        'UPLOAD_FOLDER',
        os.path.join(os.path.dirname(BASE_DIR), 'datasets')
    )
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
    ALLOWED_EXTENSIONS = {'pdf', 'csv', 'xlsx', 'xls', 'txt', 'docx', 'json', 'mp3', 'wav', 'm4a'}
    
    # Audio Output Settings
    AUDIO_OUTPUT_FOLDER = os.path.join(BASE_DIR, 'static', 'audio')
