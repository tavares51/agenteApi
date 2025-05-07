from fastapi import APIRouter
from services.chat_service import process_question
from model.models import ChatRequest
from utils.fix import fix_base64_padding
import tempfile
import base64

router = APIRouter()


@router.post("/chat")
async def chat_endpoint(request: ChatRequest):     
    return await process_question(
        question=request.pergunta
        , user_id=request.user
        , base64=request.arquivo_base64
        , filename=request.nome_arquivo
    )
