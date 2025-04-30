import os
import easyocr
from dotenv import load_dotenv
from openai import OpenAI


class InterpretarImagemTool:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def run(self, image_path: str) -> str:
        with open(image_path, "rb") as img_file:
            response = self.client.chat.completions.create(
                model="gpt-4o",  # Ou "gpt-4-turbo", se quiser
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text",
                                "text": "Extraia todo o texto contido nesta imagem."},
                            {"type": "image", "image": img_file.read()},
                        ]
                    }
                ],
                temperature=0,
            )

        conteudo_extraido = response.choices[0].message.content.strip()

        if not conteudo_extraido:
            return "⚠️ Nenhum texto foi extraído da imagem. Verifique se ela contém informações legíveis."

        return (
            "🧠 **Interpretação da Imagem**\n\n"
            "Com base no conteúdo extraído da imagem, segue uma interpretação preliminar:\n\n"
            f"```\n{conteudo_extraido}\n```\n\n"
            "🔍 Posso analisar esse conteúdo e gerar um resumo, relatório ou responder perguntas sobre ele."
        )


class InterpretarImagemToolFree:
    def __init__(self):
        self.reader = easyocr.Reader(['pt', 'en'])  # OCR em português e inglês

    def run(self, image_path: str) -> str:
        results = self.reader.readtext(image_path, detail=0, paragraph=True)
        conteudo_extraido = "\n".join(results).strip()

        if not conteudo_extraido:
            return "⚠️ Nenhum texto foi extraído da imagem. Verifique se ela contém informações legíveis."

        return (
            "🧠 **Interpretação da Imagem**\n\n"
            "Com base no conteúdo extraído da imagem, segue uma interpretação preliminar:\n\n"
            f"```\n{conteudo_extraido}\n```\n\n"
            "🔍 Posso analisar esse conteúdo e gerar um resumo, relatório ou responder perguntas sobre ele."
        )
