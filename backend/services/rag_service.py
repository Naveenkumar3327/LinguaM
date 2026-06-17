import os
import re
import json
import math
import random
import requests
from backend.config import Config

# Try importing parsing packages, fail gracefully to native loaders if unavailable
try:
    import pypdf
except ImportError:
    pypdf = None

try:
    import docx
except ImportError:
    docx = None

try:
    import pandas as pd
except ImportError:
    pd = None

# Try importing chromadb, fall back to SQLite/JSON custom Vector DB if unavailable
try:
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMADB = True
except ImportError:
    HAS_CHROMADB = False

class MockVectorDB:
    """
    A pure-Python vector database fallback that replicates the ChromaDB collection API.
    Used when ChromaDB cannot be compiled or imported locally.
    Stores data in a local JSON file in the vector_db folder.
    """
    def __init__(self, persist_dir):
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)
        self.db_file = os.path.join(persist_dir, 'mock_chroma.json')
        self.collections = {}
        self._load()

    def _load(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    self.collections = json.load(f)
            except Exception:
                self.collections = {}

    def _save(self):
        try:
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(self.collections, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving Mock Vector DB: {e}")

    class Collection:
        def __init__(self, name, parent):
            self.name = name
            self.parent = parent
            if name not in self.parent.collections:
                self.parent.collections[name] = []
                self.parent._save()

        def add(self, documents, embeddings, metadatas, ids):
            collection_data = self.parent.collections[self.name]
            for doc, emb, meta, doc_id in zip(documents, embeddings, metadatas, ids):
                # Avoid duplicate IDs
                existing = [x for x in collection_data if x['id'] == doc_id]
                if existing:
                    collection_data.remove(existing[0])
                
                collection_data.append({
                    'id': doc_id,
                    'document': doc,
                    'embedding': emb,
                    'metadata': meta
                })
            self.parent._save()

        def query(self, query_embeddings, n_results=3, where=None):
            collection_data = self.parent.collections[self.name]
            query_vector = query_embeddings[0]
            
            # Apply filter where if specified (e.g. metadata filters)
            filtered_data = []
            for item in collection_data:
                keep = True
                if where:
                    for key, val in where.items():
                        if item['metadata'].get(key) != val:
                            keep = False
                            break
                if keep:
                    filtered_data.append(item)
            
            # Calculate Cosine Similarities
            results_with_score = []
            for item in filtered_data:
                item_vector = item['embedding']
                
                # Math check
                dot = sum(a * b for a, b in zip(query_vector, item_vector))
                norm_q = math.sqrt(sum(a * a for a in query_vector))
                norm_i = math.sqrt(sum(a * a for a in item_vector))
                
                similarity = dot / (norm_q * norm_i) if (norm_q * norm_i) > 0 else 0
                results_with_score.append((similarity, item))
            
            # Sort by descending similarity
            results_with_score.sort(key=lambda x: x[0], reverse=True)
            top_results = results_with_score[:n_results]
            
            # Format equivalent to ChromaDB response
            response = {
                'documents': [[x[1]['document'] for x in top_results]],
                'metadatas': [[x[1]['metadata'] for x in top_results]],
                'distances': [[1 - x[0] for x in top_results]], # ChromaDB returns distances (1 - cosine)
                'ids': [[x[1]['id'] for x in top_results]]
            }
            return response

        def delete(self, where=None):
            collection_data = self.parent.collections[self.name]
            if not where:
                self.parent.collections[self.name] = []
            else:
                new_data = []
                for item in collection_data:
                    keep = False
                    for key, val in where.items():
                        if item['metadata'].get(key) != val:
                            keep = True
                            break
                    if keep:
                        new_data.append(item)
                    self.parent.collections[self.name] = new_data
            self.parent._save()

        def count(self):
            return len(self.parent.collections[self.name])

    def get_or_create_collection(self, name):
        return self.Collection(name, self)

    def delete_collection(self, name):
        if name in self.collections:
            del self.collections[name]
            self._save()

    def list_collections(self):
        class CollectionObj:
            def __init__(self, name):
                self.name = name
        return [CollectionObj(name) for name in self.collections.keys()]

class RAGService:
    def __init__(self):
        self.persist_dir = Config.CHROMADB_PERSIST_DIR
        self.embedding_model = "nomic-embed-text"
        
        # Initialize chroma client or mock client
        if HAS_CHROMADB:
            try:
                self.client = chromadb.PersistentClient(path=self.persist_dir)
                print("[RAGService] ChromaDB initialized successfully.")
            except Exception as e:
                print(f"[RAGService] ChromaDB initialization failed: {e}. Falling back to Mock DB.")
                self.client = MockVectorDB(self.persist_dir)
        else:
            print("[RAGService] ChromaDB package not installed. Falling back to Mock DB.")
            self.client = MockVectorDB(self.persist_dir)

    def generate_embedding(self, text):
        """
        Request embeddings from local Ollama service.
        If offline/unavailable, generate a deterministic pseudo-random embedding vector.
        """
        url = f"{Config.OLLAMA_BASE_URL}/api/embeddings"
        payload = {
            "model": self.embedding_model,
            "prompt": text
        }
        
        try:
            response = requests.post(url, json=payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                # Return vector list
                return data.get("embedding")
        except Exception:
            pass  # Fallback to mock embedding below
            
        # Mock embedding logic: 384 dimensions deterministic float list
        random.seed(hash(text))
        vector = [random.uniform(-1, 1) for _ in range(384)]
        # Normalize vector
        magnitude = math.sqrt(sum(x * x for x in vector))
        if magnitude > 0:
            vector = [x / magnitude for x in vector]
        return vector

    def get_collection(self, collection_name="linguam_knowledge"):
        return self.client.get_or_create_collection(collection_name)

    def parse_file(self, file_path):
        """
        Parses text content from PDF, CSV, Excel, TXT, DOCX, or JSON.
        """
        ext = file_path.split('.')[-1].lower()
        text = ""

        if ext == 'txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()

        elif ext == 'pdf':
            if pypdf:
                try:
                    reader = pypdf.PdfReader(file_path)
                    for page in reader.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + "\n"
                except Exception as e:
                    print(f"Error parsing PDF: {e}")
            else:
                # Fallback to reading file lines as strings
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()

        elif ext == 'docx':
            if docx:
                try:
                    doc = docx.Document(file_path)
                    for para in doc.paragraphs:
                        text += para.text + "\n"
                except Exception as e:
                    print(f"Error parsing DOCX: {e}")
            else:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()

        elif ext in ['csv', 'xlsx', 'xls']:
            if pd and ext in ['xlsx', 'xls']:
                try:
                    df = pd.read_excel(file_path)
                    text = df.to_string()
                except Exception as e:
                    print(f"Error parsing Excel: {e}")
            elif pd and ext == 'csv':
                try:
                    df = pd.read_csv(file_path)
                    text = df.to_string()
                except Exception as e:
                    print(f"Error parsing CSV: {e}")
            else:
                # Basic text parsing fallback
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()

        elif ext == 'json':
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    text = json.dumps(data, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"Error parsing JSON: {e}")

        return text

    def chunk_text(self, text, chunk_size=600, overlap=60):
        """
        Splits text into chunks with overlaps.
        """
        # Strip duplicate whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        chunks = []
        start = 0
        text_len = len(text)
        
        if text_len <= chunk_size:
            return [text] if text else []
            
        while start < text_len:
            end = min(start + chunk_size, text_len)
            chunks.append(text[start:end])
            start += chunk_size - overlap
            
        return chunks

    def ingest_document(self, file_path, filename, domain="general"):
        """
        Parses document, generates chunks, embeds them, and saves to Vector DB.
        """
        content = self.parse_file(file_path)
        if not content:
            return 0
            
        chunks = self.chunk_text(content)
        if not chunks:
            return 0

        collection = self.get_collection()
        
        embeddings = []
        metadatas = []
        ids = []
        
        for idx, chunk in enumerate(chunks):
            emb = self.generate_embedding(chunk)
            embeddings.append(emb)
            metadatas.append({
                "filename": filename,
                "domain": domain,
                "chunk_index": idx
            })
            ids.append(f"{filename}_chunk_{idx}")
            
        collection.add(
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        return len(chunks)

    def retrieve_context(self, query, domain="general", limit=3):
        """
        Perform vector similarity search on the knowledge base.
        Retrieves top K matches matching the specific domain.
        """
        query_emb = self.generate_embedding(query)
        collection = self.get_collection()
        
        try:
            results = collection.query(
                query_embeddings=[query_emb],
                n_results=limit,
                where={"domain": domain}
            )
            
            context_list = []
            if results and results.get('documents') and len(results['documents'][0]) > 0:
                docs = results['documents'][0]
                metas = results['metadatas'][0]
                distances = results['distances'][0] if 'distances' in results else [0.0] * len(docs)
                
                for doc, meta, dist in zip(docs, metas, distances):
                    # Score calculation: Chroma uses squared L2 distance by default.
                    # Cosine distance is 1 - CosineSimilarity.
                    # We map this to a percentage accuracy score.
                    score = max(0.0, min(1.0, 1.0 - dist))
                    context_list.append({
                        "content": doc,
                        "metadata": meta,
                        "score": round(score, 3)
                    })
            
            # If no matches in domain, fallback to searching general or any domain
            if not context_list and domain != "general":
                results = collection.query(
                    query_embeddings=[query_emb],
                    n_results=limit
                )
                if results and results.get('documents') and len(results['documents'][0]) > 0:
                    docs = results['documents'][0]
                    metas = results['metadatas'][0]
                    distances = results['distances'][0] if 'distances' in results else [0.0] * len(docs)
                    
                    for doc, meta, dist in zip(docs, metas, distances):
                        score = max(0.0, min(1.0, 1.0 - dist))
                        context_list.append({
                            "content": doc,
                            "metadata": meta,
                            "score": round(score, 3)
                        })
            
            return context_list
            
        except Exception as e:
            print(f"Error querying Vector DB: {e}")
            return []

    def delete_document_chunks(self, filename):
        """
        Removes all vector embeddings matching a filename.
        """
        collection = self.get_collection()
        try:
            collection.delete(where={"filename": filename})
            return True
        except Exception as e:
            print(f"Error deleting chunks for {filename}: {e}")
            return False

    def get_stats(self):
        """
        Returns stats about vector store collections.
        """
        try:
            collection = self.get_collection()
            return {
                "active": True,
                "collection_name": "linguam_knowledge",
                "vectors_count": collection.count(),
                "provider": "chromadb" if HAS_CHROMADB else "mock-python-db"
            }
        except Exception:
            return {
                "active": False,
                "collection_name": "linguam_knowledge",
                "vectors_count": 0,
                "provider": "offline"
            }
