import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from backend.config import Config
from backend.models import db

def create_app(config_class=Config):
    app = Flask(__name__, static_folder='static')
    app.config.from_object(config_class)
    
    # Enable Cross-Origin Resource Sharing
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize database
    db.init_app(app)
    
    # Initialize JWT
    jwt = JWTManager(app)
    
    # Import and Register Blueprints
    from backend.routes.auth import auth_bp
    from backend.routes.translation import translation_bp
    from backend.routes.dataset import dataset_bp
    from backend.routes.feedback import feedback_bp
    from backend.routes.analytics import analytics_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(translation_bp, url_prefix='/api')
    app.register_blueprint(dataset_bp, url_prefix='/api/dataset')
    app.register_blueprint(feedback_bp, url_prefix='/api/feedback')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    
    # Serve TTS Audio files
    @app.route('/static/audio/<path:filename>')
    def serve_audio(filename):
        return send_from_directory(app.config['AUDIO_OUTPUT_FOLDER'], filename)
        
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({
            "status": "healthy",
            "service": "LinguaM Backend API",
            "offline_mode": True
        }), 200

    # Auto-initialize DB tables (highly convenient for local deployments)
    with app.app_context():
        db.create_all()
        
    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
