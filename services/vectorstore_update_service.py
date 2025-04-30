import os
import sys
import tempfile

# Garante que o diretório raiz está no sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    CSVLoader,
    UnstructuredWordDocumentLoader,
    UnstructuredExcelLoader
)

from firebase_admin import storage
from services.firebase_service import initialize_firebase  # <-- agora usamos seu initialize_firebase!
from db.vectorstore import setup_vectorstore

TEMP_DIR = "./tmp_docs"

def download_documents_from_firebase():
    """Baixa documentos da pasta do Firebase Storage e salva localmente"""
    # Inicializa Firebase automático (local ou Render)
    initialize_firebase()

    bucket = storage.bucket()
    blobs = list(bucket.list_blobs(prefix="documentos/"))  # Pasta 'documentos/'

    os.makedirs(TEMP_DIR, exist_ok=True)

    for blob in blobs:
        if blob.name.endswith((".pdf", ".docx", ".csv", ".txt", ".xlsx")):
            filename = os.path.basename(blob.name)
            local_path = os.path.join(TEMP_DIR, filename)
            print(f"[INFO] Baixando {filename}...")
            blob.download_to_filename(local_path)

def load_documents_from_local_folder(folder_path):
    """Carrega documentos locais usando os loaders"""
    all_docs = []
    for filename in os.listdir(folder_path):
        path = os.path.join(folder_path, filename)

        if filename.endswith(".txt"):
            loader = TextLoader(path)
        elif filename.endswith(".pdf"):
            loader = PyPDFLoader(path)
        elif filename.endswith(".csv"):
            loader = CSVLoader(path)
        elif filename.endswith(".docx"):
            loader = UnstructuredWordDocumentLoader(path)
        elif filename.endswith(".xlsx"):
            loader = UnstructuredExcelLoader(path)
        else:
            continue

        try:
            docs = loader.load()
            all_docs.extend(docs)
        except Exception as e:
            print(f"[⚠️] Erro ao carregar '{filename}': {e}")

    return all_docs

def atualizar_vectorstore_from_firebase():
    """Baixa arquivos do Firebase, carrega documentos e atualiza o Vectorstore"""
    print("[INFO] Baixando documentos do Firebase...")
    download_documents_from_firebase()

    print("[INFO] Carregando documentos baixados...")
    documents = load_documents_from_local_folder(TEMP_DIR)

    if not documents:
        print("[⚠️] Nenhum documento encontrado para atualizar.")
        return

    print(f"[INFO] {len(documents)} documentos carregados. Atualizando vectorstore...")
    setup_vectorstore(documents)

    print("[✅] Vectorstore atualizado com sucesso!")
