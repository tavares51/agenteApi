from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import uuid
from services.transcricao_service import TranscricaoServiceLocal

router = APIRouter()
transcricao_service = TranscricaoServiceLocal()

TEMP_DIR = "./static/audios"
os.makedirs(TEMP_DIR, exist_ok=True)

@router.post("/transcrever-audio", summary="Transcrever áudio", tags=["Transcrição de Áudio"])
async def transcrever_audio(file: UploadFile = File(...)):
    try:
        # Gera nome temporário para o arquivo
        ext = file.filename.split(".")[-1]
        temp_filename = f"audio_{uuid.uuid4().hex}.{ext}"
        temp_filepath = os.path.join(TEMP_DIR, temp_filename)

        # Salva o arquivo temporário
        with open(temp_filepath, "wb") as f:
            f.write(await file.read())

        # Transcreve o áudio
        texto_transcrito = transcricao_service.transcrever_audio(temp_filepath)

        # Remove o arquivo
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)

        print("texto", texto_transcrito)
        # Retorna o JSON limpo
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "Áudio transcrito com sucesso.",
                "texto": texto_transcrito
            }
        )

    except Exception as e:
        # Tenta deletar mesmo com erro
        if 'temp_filepath' in locals() and os.path.exists(temp_filepath):
            os.remove(temp_filepath)

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": f"Erro ao transcrever o áudio: {str(e)}"
            }
        )
