import unittest
import json
from backend.app import create_app
from backend.models import db, User, Translation
from backend.config import Config
from backend.services.translation_service import TranslationService

class TestTranslationPipeline(unittest.TestCase):
    def setUp(self):
        # Configure app for testing with in-memory database
        class TestConfig(Config):
            TESTING = True
            SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
            JWT_SECRET_KEY = 'test-secret'
            
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        # Create schema tables
        db.create_all()
        
        # Initialize translation service
        self.trans_service = TranslationService()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_language_detection(self):
        """Test Unicode-based offline language script analyzer"""
        # Tamil
        tamil_text = "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"
        tamil_detect = self.trans_service.detect_language(tamil_text)
        self.assertEqual(tamil_detect["language"], "Tamil")
        
        # English
        english_text = "Hello, how are you doing today?"
        english_detect = self.trans_service.detect_language(english_text)
        self.assertEqual(english_detect["language"], "English")
        
        # Kannada
        kannada_text = "ಹಲೋ, ನೀವು ಹೇಗಿದ್ದೀರಿ?"
        kannada_detect = self.trans_service.detect_language(kannada_text)
        self.assertEqual(kannada_detect["language"], "Kannada")

    def test_auth_registration_login(self):
        """Test authentication register, login, and profile fetching endpoints"""
        # 1. Register User
        reg_payload = {
            "name": "Admin User",
            "email": "admin@linguam.ai",
            "password": "securepassword123",
            "role": "super_admin"
        }
        res_reg = self.client.post('/api/auth/register', 
                                   data=json.dumps(reg_payload),
                                   content_type='application/json')
        self.assertEqual(res_reg.status_code, 201)
        reg_data = json.loads(res_reg.data)
        self.assertIn('access_token', reg_data)
        self.assertEqual(reg_data['user']['role'], 'super_admin')

        # 2. Login User
        login_payload = {
            "email": "admin@linguam.ai",
            "password": "securepassword123"
        }
        res_login = self.client.post('/api/auth/login',
                                     data=json.dumps(login_payload),
                                     content_type='application/json')
        self.assertEqual(res_login.status_code, 200)
        login_data = json.loads(res_login.data)
        self.assertIn('access_token', login_data)

    def test_translation_endpoint(self):
        """Test public translation pipeline endpoint"""
        payload = {
            "text": "Hello",
            "domain": "general"
        }
        response = self.client.post('/api/translate',
                                    data=json.dumps(payload),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('translated_text', data)
        self.assertIn('confidence', data)
        self.assertEqual(data['source_language'], 'English')

    def test_feedback_loop(self):
        """Test user feedback and rating collection"""
        # Save a mock translation record
        trans = Translation(
            source_language="English",
            source_text="Thank you",
            translated_text="നന്ദി",
            confidence_score=0.95,
            mode="general"
        )
        db.session.add(trans)
        db.session.commit()

        feedback_payload = {
            "translation_id": trans.id,
            "rating": 5,
            "correction": "നന്ദി (Nandi)"
        }
        response = self.client.post('/api/feedback',
                                    data=json.dumps(feedback_payload),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['feedback']['rating'], 5)

if __name__ == '__main__':
    unittest.main()
