import os
import gzip
import xml.etree.ElementTree as ET
import requests
import pandas as pd

API_BASE = "http://localhost:5000/api"

# Mapping language codes to display names
LANG_MAP = {
    "en": "English",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "hi": "Hindi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "ur": "Urdu"
}

def get_admin_token():
    """
    Retrieves a JWT super_admin token by logging in or registering.
    """
    credentials = {
        "email": "ingest_admin@linguam.ai",
        "password": "secure_admin_password_10928"
    }
    try:
        login_url = f"{API_BASE}/auth/login"
        response = requests.post(login_url, json=credentials)
        if response.status_code == 200:
            return response.json().get("access_token")
    except Exception as e:
        print(f"[Downloader] Auth failed: {e}")
    return None

def download_file(url, dest_path):
    """
    Downloads a file from a URL.
    """
    print(f"[Downloader] Downloading {url}...")
    try:
        response = requests.get(url, stream=True, timeout=30)
        if response.status_code == 200:
            with open(dest_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"[Downloader] Saved to {dest_path}")
            return True
        else:
            print(f"[Downloader] Download failed with status {response.status_code}")
    except Exception as e:
        print(f"[Downloader] Exception downloading file: {e}")
    return False

def parse_tmx_gz(file_path, src_lang, max_pairs=1000):
    """
    Parses a gzipped TMX file and extracts parallel translation pairs.
    """
    print(f"[Parser] Parsing TMX file: {file_path}")
    pairs = []
    try:
        with gzip.open(file_path, 'rb') as f:
            # We parse incrementally to handle large files efficiently
            context = ET.iterparse(f, events=('end',))
            
            src_val, trg_val = None, None
            for event, elem in context:
                if elem.tag == 'tuv':
                    lang = elem.attrib.get('{http://www.w3.org/XML/1998/namespace}lang', '')
                    seg = elem.find('seg')
                    if seg is not None and seg.text:
                        text = seg.text.strip()
                        if lang == src_lang:
                            src_val = text
                        elif lang == 'ml':
                            trg_val = text
                            
                elif elem.tag == 'tu':
                    if src_val and trg_val:
                        pairs.append({
                            "SourceText": src_val,
                            "MalayalamTranslation": trg_val,
                            "SourceLanguage": LANG_MAP.get(src_lang, src_lang)
                        })
                        src_val, trg_val = None, None
                        if len(pairs) >= max_pairs:
                            break
                    # Clear processed element from memory
                    elem.clear()
    except Exception as e:
        print(f"[Parser] Error parsing TMX: {e}")
    
    print(f"[Parser] Extracted {len(pairs)} parallel sentence pairs.")
    return pairs

def upload_dataset(token, file_path, domain="general"):
    """
    Ingests the parsed CSV dataset via Flask API endpoint.
    """
    filename = os.path.basename(file_path)
    url = f"{API_BASE}/dataset/upload"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    files = {
        "file": (filename, open(file_path, "rb"), "text/csv")
    }
    
    data = {
        "domain": domain
    }
    
    try:
        response = requests.post(url, headers=headers, files=files, data=data)
        if response.status_code in [200, 201]:
            res_json = response.json()
            print(f"[Ingest] Ingested {filename} successfully. Chunks: {res_json.get('total_chunks_indexed')}")
            return True
        else:
            print(f"[Ingest] Ingestion failed for {filename}: Status {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[Ingest] Exception ingesting {filename}: {e}")
    return False

def main():
    token = get_admin_token()
    if not token:
        print("[Main] Authentication failed. Make sure Flask is running on port 5000.")
        return
        
    os.makedirs("datasets", exist_ok=True)
    
    # We query OPUS for each Indian source language paired with Malayalam
    for src_code, src_name in LANG_MAP.items():
        print("\n" + "="*50)
        print(f"Processing language pair: {src_name} ({src_code}) -> Malayalam (ml)")
        print("="*50)
        
        # Query OPUS list
        url = f"https://opus.nlpl.eu/opusapi/?source={src_code}&target=ml"
        try:
            res = requests.get(url, timeout=15)
            if res.status_code != 200:
                print(f"[OPUS API] Failed to fetch catalogue for {src_name}.")
                continue
                
            corpora = res.json().get("corpora", [])
            tmx_corpora = [c for c in corpora if c.get("preprocessing") == "tmx"]
            
            if not tmx_corpora:
                print(f"[OPUS API] No TMX format datasets found for {src_name}.")
                continue
            
            # Select the best corpus: prefer Tatoeba, then pmindia, then TED2020, then others
            selected_corpus = None
            for name in ["Tatoeba", "pmindia", "TED2020", "wikimedia", "Anuvaad"]:
                matches = [c for c in tmx_corpora if name.lower() in c.get("corpus", "").lower()]
                if matches:
                    # Sort to get the latest version
                    matches.sort(key=lambda x: x.get("version", ""), reverse=True)
                    selected_corpus = matches[0]
                    break
                    
            if not selected_corpus:
                selected_corpus = tmx_corpora[0]
                
            print(f"[OPUS] Selected corpus: {selected_corpus.get('corpus')} (Version: {selected_corpus.get('version')})")
            download_url = selected_corpus.get("url")
            
            # Temporary file destination
            temp_tmx_path = os.path.join("datasets", f"temp_{src_code}_ml.tmx.gz")
            
            # Download and parse
            if download_file(download_url, temp_tmx_path):
                pairs = parse_tmx_gz(temp_tmx_path, src_code, max_pairs=1000)
                
                if pairs:
                    # Save parallel pairs to a clean CSV
                    csv_path = os.path.join("datasets", f"online_{src_code}_ml.csv")
                    df = pd.DataFrame(pairs)
                    df.to_csv(csv_path, index=False, encoding="utf-8")
                    print(f"[Main] Saved cleaned parallel pairs to {csv_path}")
                    
                    # Ingest via Flask backend (RAG indexation)
                    domain = "general" if src_code != "en" else "educational"
                    upload_dataset(token, csv_path, domain=domain)
                    
                    # Delete the clean CSV file after indexing to save space if needed
                    # Or keep it in datasets directory for user reference.
                    
                # Clean up temporary downloaded .tmx.gz file
                if os.path.exists(temp_tmx_path):
                    os.remove(temp_tmx_path)
                    
        except Exception as e:
            print(f"[Main] Exception processing {src_name}: {e}")

if __name__ == "__main__":
    main()
