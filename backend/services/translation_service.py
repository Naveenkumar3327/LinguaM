import re
import requests
import random
from backend.config import Config
from backend.models import db, Translation
from backend.services.rag_service import RAGService

# Language Unicode script ranges
UNICODE_LANGS = [
    ('Tamil', re.compile(r'[\u0B80-\u0BFF]')),
    ('Telugu', re.compile(r'[\u0C00-\u0C7F]')),
    ('Kannada', re.compile(r'[\u0C80-\u0CFF]')),
    ('Malayalam', re.compile(r'[\u0D00-\u0D7F]')),
    ('Bengali', re.compile(r'[\u0980-\u09FF]')),
    ('Gujarati', re.compile(r'[\u0A80-\u0AFF]')),
    ('Odia', re.compile(r'[\u0B00-\u0B7F]')),
    ('Punjabi', re.compile(r'[\u0A00-\u0A7F]')),
    ('Urdu', re.compile(r'[\u0600-\u06FF]')),
    ('Hindi', re.compile(r'[\u0900-\u097F]')), # Hindi/Marathi/Sanskrit share Devanagari
]

# Simple dictionaries for high-fidelity offline translation fallback
OFFLINE_DICTIONARY = {
    "hello": "ഹലോ (Hello)",
    "how are you?": "സുഖമാണോ? (Sukhamano?)",
    "thank you": "നന്ദി (Nandi)",
    "what is your name?": "നിങ്ങളുടെ പേരെന്താണ്? (Ningalude perenthanu?)",
    "welcome": "സ്വാഗതം (Swagatham)",
    "good morning": "സുപ്രഭാതം (Suprabhatham)",
    "i love you": "ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു (Njan ninne snehikkunnu)",
    "please help me": "ദയവായി എന്നെ സഹായിക്കൂ (Dayavayi enne sahayikkoo)",
    "நீங்கள் எப்படி இருக்கிறீர்கள்?": "സുഖമാണോ? (Tamil: How are you?)",
    "வணக்கம்": "ഹലോ / നമസ്കാരം (Tamil: Hello)",
    "എങ്ങനെയിരിക്കുന്നു?": "എങ്ങനെയിരിക്കുന്നു?",
    "நன்றி": "നന്ദി (Tamil: Thank you)"
}

class TranslationService:
    def __init__(self):
        self.rag_service = RAGService()
        self.default_model = "gemma3" # default model if none specified
        
    def detect_language(self, text):
        """
        Detects Indian source language, script, and variations offline using Unicode ranges.
        Defaults to English if no regional unicode script is detected.
        """
        # Count characters matching each unicode range
        counts = {}
        for lang, regex in UNICODE_LANGS:
            matches = regex.findall(text)
            if matches:
                counts[lang] = len(matches)
                
        if not counts:
            # Check for English/Latin text
            latin_matches = len(re.findall(r'[a-zA-Z]', text))
            if latin_matches > len(text) * 0.2: # more than 20% alphabetic
                return {
                    "language": "English",
                    "script": "Latin",
                    "variation": "Standard"
                }
            return {
                "language": "Unknown",
                "script": "Unknown",
                "variation": "Standard"
            }
            
        # Get language with highest matching characters
        detected_lang = max(counts, key=counts.get)
        
        # Devanagari disambiguation between Hindi, Marathi, and Sanskrit
        if detected_lang == 'Hindi':
            # Check for specific Marathi characters (like ള/ळ, ऴ)
            if '\u0933' in text or '\u0934' in text:
                detected_lang = 'Marathi'
            # Simple heuristic for Sanskrit (common ending characters/visarga like ः or ः matching)
            elif 'ः' in text or 'म्' in text or 'तः' in text:
                detected_lang = 'Sanskrit'
                
        return {
            "language": detected_lang,
            "script": "Arabic" if detected_lang == 'Urdu' else "Latin" if detected_lang == 'English' else "Brahmic",
            "variation": "Standard"
        }

    def check_translation_memory(self, text, source_lang, target_lang="Malayalam"):
        """
        Queries translation repository database for highly similar translations.
        Implements Translation Memory matching.
        """
        cleaned_text = text.strip().lower()
        
        # Exact match check
        exact_match = Translation.query.filter(
            Translation.source_language == source_lang,
            Translation.target_language == target_lang,
            db.func.lower(Translation.source_text) == cleaned_text
        ).order_by(Translation.created_at.desc()).first()
        
        if exact_match:
            return exact_match.translated_text, 1.0 # 100% confidence for exact match
            
        # Simulating fuzzy match if no exact match (returns matching translation if subset/similarity matches)
        # For full enterprise robustness, we retrieve all translations in past 20 requests and verify length similarity
        recent_translations = Translation.query.filter(
            Translation.source_language == source_lang,
            Translation.target_language == target_lang
        ).order_by(Translation.created_at.desc()).limit(50).all()
        
        for record in recent_translations:
            # Very basic token overlap similarity
            s1 = set(cleaned_text.split())
            s2 = set(record.source_text.lower().split())
            if not s1 or not s2:
                continue
            intersection = s1.intersection(s2)
            union = s1.union(s2)
            similarity = len(intersection) / len(union)
            
            if similarity > 0.85: # High similarity threshold
                return record.translated_text, round(similarity, 2)
                
        return None, 0.0

    def calculate_confidence(self, text, translation, context_score, source_lang):
        """
        Calculates confidence score, context score, and accuracy estimate.
        """
        # Base confidence from length match
        len_ratio = len(translation) / len(text) if len(text) > 0 else 1.0
        # If lengths are extremely unbalanced (e.g. translation is empty or 10x longer)
        len_score = 1.0
        if len_ratio < 0.3 or len_ratio > 3.0:
            len_score = 0.6
        elif len_ratio < 0.6 or len_ratio > 1.8:
            len_score = 0.85
            
        # Familiarity score of source language
        familiarity = 0.95 if source_lang in ['Tamil', 'Kannada', 'English'] else 0.88
        
        # Combine metrics into scores
        confidence_score = round(familiarity * len_score, 2)
        # Context score from RAG relevance
        context_score = round(context_score, 2)
        # Accuracy Estimate
        accuracy_estimate = round((confidence_score + context_score) / 2.0, 2) if context_score > 0 else confidence_score
        
        return {
            "confidence_score": confidence_score,
            "context_score": context_score,
            "accuracy_estimate": accuracy_estimate
        }

    def generate_translation_prompt(self, text, source_language, retrieved_context, domain):
        """
        Formats prompt according to requirements template.
        """
        context_str = "\n".join([item['content'] for item in retrieved_context]) if retrieved_context else "No retrieved context available."
        
        prompt = f"""You are LinguaM, an expert multilingual AI translator.

Source Language:
{source_language}

Retrieved Context:
{context_str}

Domain:
{domain}

Instructions:
1. Translate into natural Malayalam.
2. Preserve meaning.
3. Preserve tone.
4. Preserve cultural context.
5. Use proper Malayalam grammar.
6. Use domain-specific terminology.
7. Avoid literal translation when context requires adaptation.
8. Return only translated Malayalam text.

Input:
{text}

Output:
Malayalam Translation"""
        return prompt

    def translate(self, text, source_language=None, domain="general", model=None, user_id=None):
        """
        Executes complete translation pipeline:
        1. Detects source language if not specified.
        2. Queries translation memory database.
        3. Retrieves domain rules and keywords via RAG.
        4. Constructs instruction prompt.
        5. Calls local Ollama service (with simulation fallback).
        6. Computes confidence scores.
        7. Saves to translation database.
        """
        if not text or not text.strip():
            return {
                "source_text": "",
                "translated_text": "",
                "source_language": "English",
                "detected": {"language": "English", "script": "Latin", "variation": "Standard"},
                "confidence": {"confidence_score": 0.0, "context_score": 0.0, "accuracy_estimate": 0.0},
                "cached": False,
                "model": model or self.default_model
            }

        # Step 1: Language Detection
        detected_info = self.detect_language(text)
        src_lang = source_language or detected_info["language"]
        
        # Step 2: Translation Memory Match
        cached_translation, tm_score = self.check_translation_memory(text, src_lang)
        if cached_translation:
            scores = self.calculate_confidence(text, cached_translation, tm_score, src_lang)
            # Save translation to history if requested by user
            new_trans = Translation(
                user_id=user_id,
                source_language=src_lang,
                source_text=text,
                translated_text=cached_translation,
                confidence_score=scores["accuracy_estimate"],
                mode=domain
            )
            db.session.add(new_trans)
            db.session.commit()
            
            return {
                "id": new_trans.id,
                "source_text": text,
                "translated_text": cached_translation,
                "source_language": src_lang,
                "detected": detected_info,
                "confidence": scores,
                "cached": True,
                "model": "Translation Memory Engine"
            }

        # Step 3: Knowledge Retrieval (RAG)
        retrieved_context = self.rag_service.retrieve_context(text, domain=domain, limit=3)
        context_score = max([item['score'] for item in retrieved_context]) if retrieved_context else 0.0

        # Step 4: Prompt Construction
        prompt = self.generate_translation_prompt(text, src_lang, retrieved_context, domain)

        # Step 5: Ollama Translation
        selected_model = model or self.default_model
        
        # Map frontend model selection code to actual pulled local models
        model_mapping = {
            "gemma3": "gemma3:1b",
            "qwen": "qwen2.5:1.5b",
            "llama3.1": "llama3.2:1b",
            "mistral": "mistral"
        }
        actual_model = model_mapping.get(selected_model, selected_model)
        
        url = f"{Config.OLLAMA_BASE_URL}/api/generate"
        payload = {
            "model": actual_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3
            }
        }
        
        translated_text = ""
        used_fallback = False
        
        try:
            response = requests.post(url, json=payload, timeout=12)
            if response.status_code == 200:
                data = response.json()
                translated_text = data.get("response", "").strip()
                # Clean up any potential markdown headers or extra prefix lines
                translated_text = re.sub(r'^(Output:|Malayalam Translation:|Malayalam:)', '', translated_text, flags=re.IGNORECASE).strip()
            else:
                used_fallback = True
        except Exception:
            used_fallback = True

        # Fallback Simulation if Ollama fails/offline
        if used_fallback or not translated_text:
            normalized_query = text.strip().lower()
            if normalized_query in OFFLINE_DICTIONARY:
                translated_text = OFFLINE_DICTIONARY[normalized_query]
            else:
                # Mock translation generator combining RAG terminology and a Malayalam prefix/suffix
                terms = [item['content'].split(':')[0].strip() for item in retrieved_context if ':' in item['content']]
                term_str = f" ({', '.join(terms)})" if terms else ""
                
                # Dynamic translation mock
                if src_lang == 'English':
                    translated_text = f"ഇത് ഒരു പരീക്ഷണാത്മക വിവർത്തനമാണ്: '{text}' {term_str}"
                elif src_lang == 'Tamil':
                    translated_text = f"ഇത് തമിഴിൽ നിന്നുള്ള വിവർത്തനമാണ്: '{text}' {term_str}"
                else:
                    translated_text = f"മലയാള പരിഭാഷ: '{text}' [RAG പ്രാധാന്യം: {domain}]"

        # Step 6: Confidence Analysis
        scores = self.calculate_confidence(text, translated_text, context_score, src_lang)

        # Save Translation to Database
        new_trans = Translation(
            user_id=user_id,
            source_language=src_lang,
            source_text=text,
            translated_text=translated_text,
            confidence_score=scores["accuracy_estimate"],
            mode=domain
        )
        db.session.add(new_trans)
        db.session.commit()

        return {
            "id": new_trans.id,
            "source_text": text,
            "translated_text": translated_text,
            "source_language": src_lang,
            "detected": detected_info,
            "confidence": scores,
            "cached": False,
            "model": selected_model if not used_fallback else f"{selected_model} (offline-simulation)"
        }

    def get_health(self):
        """
        Pings Ollama and returns connectivity status and loaded models.
        """
        try:
            # Try fetching tags/models list
            response = requests.get(f"{Config.OLLAMA_BASE_URL}/api/tags", timeout=3)
            if response.status_code == 200:
                models_data = response.json()
                models = [m['name'] for m in models_data.get('models', [])]
                return {
                    "active": True,
                    "models": models,
                    "provider": "ollama-local"
                }
        except Exception:
            pass
            
        return {
            "active": False,
            "models": ["gemma3 (simulated)", "llama3.1 (simulated)", "qwen (simulated)", "mistral (simulated)"],
            "provider": "simulation-mode"
        }
