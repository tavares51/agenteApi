from fastapi import FastAPI
from routes.chat_route import router as chat_router
#from routes import transcricao_route
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

app = FastAPI(
    title="Agente API de IA 🤖", 
    description="API para Chat Maná", 
    version="1.0.0",  
    docs_url="/docs",    
)

# Middleware de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite todas as origens
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/downloads", StaticFiles(directory="downloads"), name="downloads")

# Rotas
app.include_router(chat_router, prefix="/api", tags=["Chat"])
#app.include_router(transcricao_route.router, prefix="/transcrever", tags=["Transcrição"])
