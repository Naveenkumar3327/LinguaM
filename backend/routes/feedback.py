from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import db, Feedback, Translation
from backend.routes.auth import role_required, get_user_id_from_jwt
from backend.services.rag_service import RAGService

feedback_bp = Blueprint('feedback', __name__)
rag_service = RAGService()

@feedback_bp.route('', methods=['POST'])
def submit_feedback():
    """
    Submits rating and corrections.
    If user supplies correction, we embed the pair and add it to our knowledge collections.
    """
    data = request.get_json() or {}
    translation_id = data.get('translation_id')
    rating = data.get('rating')
    correction = data.get('correction')
    
    if not translation_id or not rating:
        return jsonify({"error": "Missing translation_id or rating"}), 400
        
    # Verify translation exists
    translation = Translation.query.get(translation_id)
    if not translation:
        return jsonify({"error": "Translation record not found"}), 404
        
    user_id = get_user_id_from_jwt()
    
    # Store feedback
    feedback = Feedback(
        translation_id=translation_id,
        user_id=user_id,
        rating=rating,
        correction=correction
    )
    db.session.add(feedback)
    db.session.commit()
    
    # If a corrections is supplied, index it into ChromaDB as translation memory
    if correction and correction.strip():
        collection = rag_service.get_collection()
        # Formulate mapping context
        phrase_mapping = f"Correction Term - Source: {translation.source_text} | Malayalam Translation: {correction}"
        emb = rag_service.generate_embedding(translation.source_text)
        
        try:
            collection.add(
                documents=[phrase_mapping],
                embeddings=[emb],
                metadatas=[{
                    "filename": f"user_correction_{feedback.id}",
                    "domain": translation.mode,
                    "type": "correction"
                }],
                ids=[f"correction_{feedback.id}"]
            )
        except Exception as e:
            print(f"Error vector indexing user correction: {e}")
            
    return jsonify({
        "message": "Feedback submitted successfully",
        "feedback": feedback.to_json()
    }), 201

@feedback_bp.route('', methods=['GET'])
@jwt_required()
@role_required(['super_admin', 'translator'])
def list_feedback():
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    results = []
    
    for fb in feedbacks:
        trans = Translation.query.get(fb.translation_id)
        results.append({
            "id": fb.id,
            "translation_id": fb.translation_id,
            "rating": fb.rating,
            "correction": fb.correction,
            "created_at": fb.created_at.isoformat(),
            "source_text": trans.source_text if trans else None,
            "translated_text": trans.translated_text if trans else None,
            "source_language": trans.source_language if trans else None,
            "mode": trans.mode if trans else None
        })
        
    return jsonify(results), 200
