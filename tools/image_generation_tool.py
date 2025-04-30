import uuid
import os
import requests
from PIL import Image
from openai import OpenAI
from dotenv import load_dotenv

class ImageGenerationTool:
    def __init__(self):
        self.output_dir = "./static/imagens"
        os.makedirs(self.output_dir, exist_ok=True)

    def run(self, prompt: str) -> str:
        #os.environ.pop("OPENAI_API_KEY", None)
        load_dotenv()
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        # Gera imagem
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            n=1
        )
        image_url = response.data[0].url
        
        # Baixar a imagem da URL
        img_response = requests.get(image_url)
        if img_response.status_code == 200:
            filename = f"imagem_{uuid.uuid4().hex}.png"
            filepath = os.path.join(self.output_dir, filename)
            with open(filepath, "wb") as f:
                f.write(img_response.content)
        else:
            return "❌ Erro ao baixar a imagem gerada."

        # Retorna o caminho da imagem local
        url = f"/static/imagens/{filename}"
        return (
            f"🖼️ **Imagem gerada com base no prompt:** {prompt}\n\n"
            f"![Imagem]({url})\n\n"
            f"🔗 [Clique para visualizar em nova aba]({url})"
        )