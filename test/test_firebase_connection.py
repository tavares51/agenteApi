# test_firebase_connection.py

import os
import firebase_admin
from firebase_admin import credentials, storage
from dotenv import load_dotenv

load_dotenv()

def test_firebase():
    if not firebase_admin._apps:
        print("[INFO] Inicializando Firebase...")
        cred = credentials.Certificate(os.getenv("FIREBASE_CREDENTIALS_PATH", "firebase_key.json"))
        firebase_admin.initialize_app(cred, {
            'storageBucket': os.getenv("FIREBASE_STORAGE_BUCKET")
        })

    print("[✅] Firebase inicializado!")
    bucket = storage.bucket()
    print(f"[✅] Bucket encontrado: {bucket.name}")

if __name__ == "__main__":
    test_firebase()
