from faster_whisper import WhisperModel

class TranscricaoServiceLocal:
    def __init__(self):
        # Pode escolher tiny, base, small, medium...
        self.model = WhisperModel("base", device="cpu", compute_type="int8")

    def transcrever_audio(self, audio_path: str) -> str:
        try:
            # Melhorias aplicadas:
            segments, info = self.model.transcribe(
                audio_path,
                language="pt",        # Força português
                beam_size=5,           # Aumenta qualidade da transcrição
                best_of=5              # Escolhe a melhor de 5 tentativas
            )

            # Junta todo o texto segmentado
            texto = " ".join(segment.text for segment in segments)
            return texto.strip()

        except Exception as e:
            raise Exception(f"Erro ao transcrever o áudio localmente: {e}")
