import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
from backend.models import db, Dataset
from backend.routes.auth import role_required
from backend.services.rag_service import RAGService

dataset_bp = Blueprint('dataset', __name__)
rag_service = RAGService()

@dataset_bp.route('/upload', methods=['POST'])
@jwt_required()
@role_required(['super_admin'])
def upload_dataset():
    """
    RAG ingestion pipeline.
    Upload file -> Parse -> Chunk -> Embed -> Store in ChromaDB.
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    domain = request.form.get('domain', 'general')
    
    if file.filename == '':
        return jsonify({"error": "Selected file is empty"}), 400
        
    if domain not in ['general', 'educational', 'government', 'medical', 'legal', 'technical', 'business', 'academic']:
        return jsonify({"error": "Invalid translation domain mode"}), 400
        
    filename = secure_filename(file.filename)
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)
    
    try:
        # Ingest document chunks into Vector Database
        chunks_count = rag_service.ingest_document(file_path, filename, domain)
        
        if chunks_count == 0:
            # Clean up empty file
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({"error": "No content could be extracted or indexed"}), 400
            
        # Store metadata in DB
        dataset = Dataset(
            filename=filename,
            domain=domain,
            chunks=chunks_count
        )
        db.session.add(dataset)
        db.session.commit()
        
        return jsonify({
            "message": "Dataset uploaded and indexed successfully",
            "dataset": dataset.to_json(),
            "total_chunks_indexed": chunks_count
        }), 201
        
    except Exception as e:
        # Cleanup file if failed
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({"error": f"Failed to ingest dataset: {str(e)}"}), 500

@dataset_bp.route('/list', methods=['GET'])
@jwt_required()
@role_required(['super_admin', 'translator'])
def list_datasets():
    datasets = Dataset.query.order_by(Dataset.uploaded_at.desc()).all()
    return jsonify([d.to_json() for d in datasets]), 200

@dataset_bp.route('/<int:dataset_id>', methods=['DELETE'])
@jwt_required()
@role_required(['super_admin'])
def delete_dataset(dataset_id):
    dataset = Dataset.query.get_or_404(dataset_id)
    
    try:
        # Remove from vector db
        rag_service.delete_document_chunks(dataset.filename)
        
        # Remove original file if it exists
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], dataset.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            
        # Delete DB reference
        db.session.delete(dataset)
        db.session.commit()
        
        return jsonify({"message": "Dataset and vector embeddings purged successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to delete dataset: {str(e)}"}), 500
