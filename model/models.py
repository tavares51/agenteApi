from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    pergunta: str
    user: str
    nome_arquivo: Optional[str] = None  # Para PDF, TXT
    arquivo_base64: Optional[str] = None  # Para PDF, TXT
    arquivo_image64: Optional[str] = None  # Para imagens (JPG, PNG)
