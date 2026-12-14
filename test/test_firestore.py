import os
# teste_conn_firestore_async.py
import asyncio
import sys
import firebase_admin
from firebase_admin import credentials, firestore_async

cred = credentials.Certificate(os.getenv("FIREBASE_CREDENTIALS_PATH", "firebase_key.json"))
app = firebase_admin.initialize_app(cred)
db = firestore_async.client(app)
print("Conectado")


async def main():
    print("✔️  Conectado ao Firestore (cliente async)")
    doc_ref = db.collection("demo").document("ping")
    snap = await doc_ref.get()         
    if snap.exists:
        print("✔️  Documento lido:", snap.to_dict())
    else:
        print("⚠️  Documento não existe, mas a conexão funcionou.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        sys.exit(f"❌  Falha: {e}")
