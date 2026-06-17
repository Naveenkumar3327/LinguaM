from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from backend.models import db, User, Translation, Dataset, Feedback
from backend.routes.auth import role_required
from backend.services.translation_service import TranslationService
from backend.services.rag_service import RAGService

analytics_bp = Blueprint('analytics', __name__)
trans_service = TranslationService()
rag_service = RAGService()

@analytics_bp.route('', methods=['GET'])
@jwt_required()
@role_required(['super_admin', 'translator'])
def get_analytics():
    """
    Returns general dashboard stats and charts datasets.
    """
    total_users = User.query.count()
    total_translations = Translation.query.count()
    total_datasets = Dataset.query.count()
    total_feedback = Feedback.query.count()
    
    # Language distribution
    lang_dist = db.session.query(
        Translation.source_language, 
        func.count(Translation.id)
    ).group_by(Translation.source_language).all()
    
    languages = {lang: count for lang, count in lang_dist}
    
    # Domain usage distribution
    domain_dist = db.session.query(
        Translation.mode, 
        func.count(Translation.id)
    ).group_by(Translation.mode).all()
    
    domains = {domain: count for domain, count in domain_dist}
    
    # Average confidence score
    avg_conf_row = db.session.query(func.avg(Translation.confidence_score)).first()
    avg_confidence = round(float(avg_conf_row[0]), 2) if avg_conf_row and avg_conf_row[0] is not None else 0.0
    
    # Feedback average rating
    avg_rating_row = db.session.query(func.avg(Feedback.rating)).first()
    avg_rating = round(float(avg_rating_row[0]), 2) if avg_rating_row and avg_rating_row[0] is not None else 0.0

    # Request trends (last 7 days simulation/records)
    # Aggregating count by date
    trends_query = db.session.query(
        func.date(Translation.created_at), 
        func.count(Translation.id)
    ).group_by(func.date(Translation.created_at)).order_by(func.date(Translation.created_at).desc()).limit(7).all()
    
    trends = [{"date": str(date), "count": count} for date, count in trends_query]
    
    return jsonify({
        "stats": {
            "total_users": total_users,
            "total_translations": total_translations,
            "total_datasets": total_datasets,
            "total_feedback": total_feedback,
            "avg_confidence": avg_confidence,
            "avg_rating": avg_rating
        },
        "charts": {
            "languages": languages,
            "domains": domains,
            "trends": trends
        }
    }), 200

@analytics_bp.route('/reports', methods=['GET'])
@jwt_required()
@role_required(['super_admin'])
def get_reports():
    """
    Returns AI system health, active models, database logs, and vector count telemetry.
    """
    ollama_health = trans_service.get_health()
    rag_health = rag_service.get_stats()
    
    return jsonify({
        "system_health": {
            "database": "connected",
            "ollama": {
                "status": "healthy" if ollama_health["active"] else "offline-simulation",
                "active_models": ollama_health["models"],
                "provider": ollama_health["provider"]
            },
            "vector_db": {
                "status": "healthy" if rag_health["active"] else "offline-simulation",
                "vectors": rag_health["vectors_count"],
                "provider": rag_health["provider"]
            }
        }
    }), 200
