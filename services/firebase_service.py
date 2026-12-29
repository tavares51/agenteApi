# services/firebase_service.py

import firebase_admin
from firebase_admin import credentials, storage
import os
from dotenv import load_dotenv

# Carrega .env
load_dotenv()

def initialize_firebase():
    """Inicializa o Firebase com o arquivo de credenciais indicado em FIREBASE_CREDENTIALS_PATH (nunca versionado)."""
    if firebase_admin._apps:
        return  # Firebase já inicializado, não faz nada

    cred = credentials.Certificate(os.getenv("FIREBASE_CREDENTIALS_PATH", "firebase_key.json"))
    firebase_admin.initialize_app(cred, {
        'storageBucket': os.getenv("FIREBASE_STORAGE_BUCKET")
    })
