from fastapi import APIRouter
from services.chat_service import process_question
from model.models import ChatRequest
from utils.fix import fix_base64_padding
import tempfile
import base64

router = APIRouter()


@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    file = None
    file_ext = None  # define manualmente como PDF neste caso

    if request.arquivo_base64:
        file_bytes = base64.b64decode(request.arquivo_base64)
        file_ext = ".pdf"  # ou .txt se você quiser usar heurísticas mais avançadas
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        file = open(tmp_path, "rb")

    elif request.arquivo_image64:
        # Se estiver no formato data URI, remove o prefixo
        if request.arquivo_image64.startswith("data:"):
            header, raw_b64 = request.arquivo_image64.split(",", 1)
        else:
            raw_b64 = request.arquivo_image64

        raw_b64 = fix_base64_padding(raw_b64)
        file_bytes = base64.b64decode(raw_b64)

        # Detecta extensão com base nos bytes iniciais
        if file_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
            file_ext = ".png"
        elif file_bytes.startswith(b'\xff\xd8\xff'):
            file_ext = ".jpg"
        else:
            file_ext = ".jpg"  # fallback

        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        file = open(tmp_path, "rb")

    return await process_question(question=request.pergunta, user_id=request.user, file=file, file_ext=file_ext, filename=request.nome_arquivo)
