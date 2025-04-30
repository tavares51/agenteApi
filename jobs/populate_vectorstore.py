import os
import sys
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    CSVLoader,
    UnstructuredWordDocumentLoader,
    UnstructuredExcelLoader
)

# Garante que o diretório raiz está no sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from db.vectorstore import setup_vectorstore

DOCUMENTS_DIR = "../docs"


def load_documents_from_folder(folder_path):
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


if __name__ == "__main__":
    print("[INFO] Carregando documentos da pasta...")
    documents = load_documents_from_folder(DOCUMENTS_DIR)

    print(
        f"[INFO] {len(documents)} documentos carregados. Atualizando vectorstore...")
    setup_vectorstore(documents)

    print("[✅] Vectorstore atualizado com sucesso.")
