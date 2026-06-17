import os
import requests

API_BASE = "http://localhost:5000/api"

def get_admin_token():
    """
    Registers a new super_admin user or logs in if already registered
    to obtain a JWT authorization token.
    """
    credentials = {
        "name": "Ingest Admin",
        "email": "ingest_admin@linguam.ai",
        "password": "secure_admin_password_10928",
        "role": "super_admin"
    }
    
    # Try registration
    try:
        register_url = f"{API_BASE}/auth/register"
        response = requests.post(register_url, json=credentials)
        if response.status_code in [200, 201]:
            data = response.json()
            print("[Ingest] Registered new super_admin successfully.")
            return data.get("access_token")
    except Exception as e:
        print(f"[Ingest] Registration failed (expected if already registered): {e}")

    # Fallback to login
    try:
        login_url = f"{API_BASE}/auth/login"
        response = requests.post(login_url, json={
            "email": credentials["email"],
            "password": credentials["password"]
        })
        if response.status_code == 200:
            data = response.json()
            print("[Ingest] Logged in as super_admin successfully.")
            return data.get("access_token")
        else:
            print(f"[Ingest] Login failed with status {response.status_code}: {response.text}")
    except Exception as e:
        print(f"[Ingest] Auth flow exception: {e}")
        
    return None

def ingest_dataset(token, file_path, domain):
    """
    Uploads a dataset file to the ingestion endpoint with domain settings.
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
            print(f"[Ingest] Ingested {filename} into '{domain}' domain successfully. Chunks: {res_json.get('total_chunks_indexed')}")
        else:
            print(f"[Ingest] Failed to ingest {filename}: Status {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[Ingest] Exception ingesting {filename}: {e}")

def main():
    token = get_admin_token()
    if not token:
        print("[Ingest] Failed to get super_admin token. Ingestion aborted.")
        return
        
    datasets_to_ingest = [
        ("general_vocab.csv", "general"),
        ("govt_terms.csv", "government"),
        ("medical_terms.csv", "medical"),
        ("legal_terms.csv", "legal")
    ]
    
    for filename, domain in datasets_to_ingest:
        file_path = os.path.join("datasets", filename)
        if os.path.exists(file_path):
            ingest_dataset(token, file_path, domain)
        else:
            print(f"[Ingest] File not found: {file_path}")

if __name__ == "__main__":
    main()
