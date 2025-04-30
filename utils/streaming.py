from langchain.callbacks.base import BaseCallbackHandler
import asyncio
from typing import AsyncGenerator

from langchain.callbacks.base import AsyncCallbackHandler

class AsyncMarkdownCallbackHandler(AsyncCallbackHandler):
    def __init__(self):
        self.queue = asyncio.Queue()

    async def on_llm_new_token(self, token: str, **kwargs):
        await self.queue.put(token)

    async def on_chat_model_start(self, serialized, prompts, **kwargs):
        # qualquer inicialização que você precise
        pass

    async def stream(self):
        while True:
            token = await self.queue.get()
            if token is None:
                break
            yield token.encode('utf-8')

    async def aclose(self):
        await self.queue.put(None)