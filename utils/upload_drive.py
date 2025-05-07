from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2 import service_account
import tempfile
import base64
import os
from dotenv import load_dotenv

# Substitua pelo ID da pasta destino no Google Drive
load_dotenv()
GOOGLE_DRIVE_FOLDER_ID = os.getenv("GOOGLE_DRIVE_FOLDER_ID")

def upload_to_google_drive(base64_file: str, filename: str) -> str:
    """Faz upload do arquivo decodificado para uma pasta no Google Drive e retorna o link."""
    # Decodifica e salva temporariamente
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp:
        tmp.write(base64.b64decode(base64_file))
        tmp_path = tmp.name

    try:
        # Autenticação com service account
        credentials = service_account.Credentials.from_service_account_file(
            "credentials.json",  # caminho para o JSON da service account
            scopes=["https://www.googleapis.com/auth/drive"]
        )
        service = build("drive", "v3", credentials=credentials)

        file_metadata = {
            "name": filename,
            "parents": [GOOGLE_DRIVE_FOLDER_ID]
        }
        media = MediaFileUpload(tmp_path, resumable=True)

        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id, webViewLink"
        ).execute()

        return file.get("webViewLink")

    finally:
        os.remove(tmp_path)
