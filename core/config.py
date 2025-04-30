import os
from dotenv import load_dotenv

os.environ.pop("OPENAI_API_KEY", None)
load_dotenv()


# config/ocr.py
import pytesseract
import os

def configurar_tesseract():
    caminho_windows = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(caminho_windows):
        pytesseract.pytesseract.tesseract_cmd = caminho_windows
    else:
        raise RuntimeError("Tesseract não encontrado no caminho padrão.")
