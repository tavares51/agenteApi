# services/firebase_service.py

import firebase_admin
from firebase_admin import credentials, storage
import os
from dotenv import load_dotenv

# Carrega .env
load_dotenv()

def initialize_firebase():
    """Inicializa o Firebase usando arquivo firebase_key.json"""
    if firebase_admin._apps:
        return  # Firebase já inicializado, não faz nada

    cred = credentials.Certificate("firebase_key.json")  # Caminho relativo ao projeto
    firebase_admin.initialize_app(cred, {
        'storageBucket': os.getenv("FIREBASE_STORAGE_BUCKET")
    })
