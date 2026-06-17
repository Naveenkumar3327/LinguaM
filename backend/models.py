from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user', nullable=False)  # super_admin, translator, user
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    translations = db.relationship('Translation', backref='user', lazy=True, cascade="all, delete-orphan")
    feedbacks = db.relationship('Feedback', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
        
    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat()
        }

class Translation(db.Model):
    __tablename__ = 'translations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    source_language = db.Column(db.String(50), nullable=False)
    target_language = db.Column(db.String(50), default='Malayalam', nullable=False)
    source_text = db.Column(db.Text, nullable=False)
    translated_text = db.Column(db.Text, nullable=False)
    confidence_score = db.Column(db.Float, default=1.0)
    mode = db.Column(db.String(30), default='general')  # general, educational, government, medical, legal, technical, business, academic
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    feedback = db.relationship('Feedback', backref='translation', uselist=False, cascade="all, delete-orphan")
    
    def to_json(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'source_language': self.source_language,
            'target_language': self.target_language,
            'source_text': self.source_text,
            'translated_text': self.translated_text,
            'confidence_score': self.confidence_score,
            'mode': self.mode,
            'created_at': self.created_at.isoformat()
        }

class Dataset(db.Model):
    __tablename__ = 'datasets'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    domain = db.Column(db.String(50), default='general', nullable=False)
    chunks = db.Column(db.Integer, default=0, nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_json(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'domain': self.domain,
            'chunks': self.chunks,
            'uploaded_at': self.uploaded_at.isoformat()
        }

class Feedback(db.Model):
    __tablename__ = 'feedbacks'
    
    id = db.Column(db.Integer, primary_key=True)
    translation_id = db.Column(db.Integer, db.ForeignKey('translations.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    rating = db.Column(db.Integer, nullable=False)  # 1 to 5
    correction = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_json(self):
        return {
            'id': self.id,
            'translation_id': self.translation_id,
            'user_id': self.user_id,
            'rating': self.rating,
            'correction': self.correction,
            'created_at': self.created_at.isoformat()
        }
