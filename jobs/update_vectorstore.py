import os
import sys

# Garante que o diretório raiz do projeto esteja no sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.vectorstore_update_service import atualizar_vectorstore_from_firebase

if __name__ == "__main__":
    atualizar_vectorstore_from_firebase()
