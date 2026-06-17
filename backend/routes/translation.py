import os
import uuid
import tempfile
import pandas as pd
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from backend.models import db, Translation
from backend.routes.auth import get_user_id_from_jwt
from backend.services.translation_service import TranslationService
from backend.services.speech_service import SpeechService

translation_bp = Blueprint('translation', __name__)
trans_service = TranslationService()
speech_service = SpeechService()

@translation_bp.route('/translate', methods=['POST'])
def translate_text():
    data = request.get_json() or {}
    text = data.get('text')
    source_language = data.get('source_language') # Optional, detected automatically
    domain = data.get('domain', 'general')
    model = data.get('model')
    
    if not text:
        return jsonify({"error": "Missing input text to translate"}), 400
        
    user_id = get_user_id_from_jwt()
    
    result = trans_service.translate(
        text=text,
        source_language=source_language,
        domain=domain,
        model=model,
        user_id=user_id
    )
    
    return jsonify(result), 200

@translation_bp.route('/translate/speak', methods=['POST'])
def text_to_speech():
    data = request.get_json() or {}
    text = data.get('text')
    voice_gender = data.get('gender', 'female')
    
    if not text:
        return jsonify({"error": "Missing text for speech generation"}), 400
        
    audio_url = speech_service.text_to_speech(text, voice_gender)
    if not audio_url:
        return jsonify({"error": "Failed to synthesize speech"}), 500
        
    return jsonify({"audio_url": audio_url}), 200

@translation_bp.route('/translate/voice', methods=['POST'])
def translate_voice():
    """
    Speech-To-Text translation pipeline.
    Accepts audio file, converts it to Malayalam text, translates, and synthesizes audio.
    """
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file uploaded"}), 400
        
    file = request.files['audio']
    if file.filename == '':
        return jsonify({"error": "Selected file is empty"}), 400
        
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, f"voice_{uuid.uuid4().hex}_{secure_filename(file.filename)}")
    file.save(temp_path)
    
    try:
        # Step 1: Speech-To-Text
        stt_result = speech_service.speech_to_text(temp_path)
        transcript = stt_result["transcript"]
        
        # Step 2: Language detection is automatic since voice is transcribed
        user_id = get_user_id_from_jwt()
        
        # Step 3: Translate transcribed text to Malayalam
        translation_result = trans_service.translate(
            text=transcript,
            source_language=stt_result.get("language"),
            domain="general",
            user_id=user_id
        )
        
        # Step 4: Synthesize translated text back to Malayalam voice
        translated_text = translation_result["translated_text"]
        speech_url = speech_service.text_to_speech(translated_text)
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
        return jsonify({
            "transcription": transcript,
            "translation": translation_result,
            "synthesized_audio_url": speech_url
        }), 200
        
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({"error": f"Speech processing failed: {str(e)}"}), 500

@translation_bp.route('/batch-translate', methods=['POST'])
def batch_translate():
    """
    Batch translation endpoint.
    Accepts CSV/Excel/TXT files, parses rows, translates each, and saves.
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    domain = request.form.get('domain', 'general')
    model = request.form.get('model')
    
    if file.filename == '':
        return jsonify({"error": "Selected file is empty"}), 400
        
    filename = secure_filename(file.filename)
    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"batch_{uuid.uuid4().hex}_{filename}")
    os.makedirs(os.path.dirname(upload_path), exist_ok=True)
    file.save(upload_path)
    
    user_id = get_user_id_from_jwt()
    ext = filename.split('.')[-1].lower()
    
    translations_list = []
    
    try:
        # Parse inputs
        if ext == 'txt':
            with open(upload_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = [line.strip() for line in f.readlines() if line.strip()]
        elif ext == 'csv':
            df = pd.read_csv(upload_path) if pd else None
            # fallback if pandas not installed
            if df is None:
                with open(upload_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = [line.split(',')[0].strip() for line in f.readlines() if line.strip()]
            else:
                lines = df.iloc[:, 0].dropna().tolist()
        elif ext in ['xlsx', 'xls']:
            df = pd.read_excel(upload_path) if pd else None
            if df is None:
                return jsonify({"error": "Pandas is required to translate Excel sheets"}), 500
            lines = df.iloc[:, 0].dropna().tolist()
        else:
            return jsonify({"error": f"Unsupported batch file extension: {ext}"}), 400

        # Translate rows (limit batch sizes to 100 for safety)
        batch_lines = lines[:100]
        for line in batch_lines:
            res = trans_service.translate(
                text=line,
                domain=domain,
                model=model,
                user_id=user_id
            )
            translations_list.append({
                "source": line,
                "translated": res["translated_text"],
                "confidence": res["confidence"]["accuracy_estimate"]
            })
            
        # Clean up batch file
        if os.path.exists(upload_path):
            os.remove(upload_path)
            
        return jsonify({
            "total_items": len(batch_lines),
            "translations": translations_list
        }), 200
        
    except Exception as e:
        if os.path.exists(upload_path):
            os.remove(upload_path)
        return jsonify({"error": f"Batch translation failed: {str(e)}"}), 500

@translation_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    current_user_id = get_jwt_identity()
    translations = Translation.query.filter_by(user_id=current_user_id).order_by(Translation.created_at.desc()).all()
    return jsonify([t.to_json() for t in translations]), 200

@translation_bp.route('/translation/<int:trans_id>', methods=['GET'])
@jwt_required()
def get_translation(trans_id):
    current_user_id = get_jwt_identity()
    trans = Translation.query.get_or_404(trans_id)
    # Check authorization (only user who created or super_admin/translator can access)
    if trans.user_id != current_user_id:
        return jsonify({"error": "Unauthorized"}), 403
    return jsonify(trans.to_json()), 200

@translation_bp.route('/translation/<int:trans_id>', methods=['DELETE'])
@jwt_required()
def delete_translation(trans_id):
    current_user_id = get_jwt_identity()
    trans = Translation.query.get_or_404(trans_id)
    if trans.user_id != current_user_id:
        return jsonify({"error": "Unauthorized"}), 403
        
    db.session.delete(trans)
    db.session.commit()
    return jsonify({"message": "Translation record deleted successfully"}), 200
