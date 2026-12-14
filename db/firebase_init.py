# firebase_init.py
import firebase_admin
import os
from firebase_admin import credentials, firestore_async

cred = credentials.Certificate(os.getenv("FIREBASE_CREDENTIALS_PATH", "firebase_key.json"))
app = firebase_admin.initialize_app(cred)
db = firestore_async.client(app)          # cliente assíncrono
