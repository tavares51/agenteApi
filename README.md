# AI Agent API · Business assistant with RAG, tools and memory

> **Portfolio case** by [Victor Tavares](https://github.com/tavares51) · Backend & Applied AI · Available for freelance and remote contracts
> 🇧🇷 [Resumo em português](#-resumo-em-português)

A production-style backend for a conversational business assistant. Users ask questions in natural language, send files, images or audio, and the agent answers using the company's own documents, web search, generated charts and images, while remembering each user's conversation.

It was built as the backend of a real client chat product (Chat Maná), set up to run on Render with a separate worker that keeps the knowledge base up to date.

---

## The problem

Small and mid-sized companies hold their knowledge in scattered documents and spreadsheets. Generic chatbots do not know that content, forget the conversation and cannot act on files or data.

## The solution

A FastAPI service that wraps an OpenAI function-calling agent (LangChain) with:

| Capability | How it works |
| --- | --- |
| **Answers grounded in company documents (RAG)** | Documents stored in Firebase are embedded into a vector store (Supabase / FAISS / Chroma) by a background worker; the agent retrieves the relevant chunks before answering |
| **Per-user memory** | Conversation history persisted per `user_id`, so follow-up questions keep context |
| **Tools the agent can call** | Web search (DuckDuckGo), chart generation, image generation, image interpretation, file analysis from base64 |
| **Audio transcription** | `/transcrever/transcrever-audio` turns voice messages into text with Whisper |
| **File delivery** | Generated charts and files are uploaded to Firebase Storage / Google Drive and returned as links |

## Architecture

```mermaid
flowchart LR
    U[Client app / chat UI] -->|POST /api/chat| API[FastAPI]
    U -->|audio| T[Transcription route<br/>Whisper]
    T --> API
    API --> AG[LangChain agent<br/>GPT-4o function calling]
    AG --> M[(Per-user memory)]
    AG --> R[Retriever]
    R --> VS[(Vector store<br/>Supabase · FAISS · Chroma)]
    AG --> TL[Tools: web search,<br/>charts, images, files]
    TL --> FS[(Firebase Storage /<br/>Google Drive)]
    W[Worker job] -->|embeds new documents| VS
    FB[(Firebase / Firestore<br/>source documents)] --> W
```

## Project structure

```
routes/        HTTP layer (chat, transcription)
services/      business logic: chat orchestration, Firebase, transcription, vector store updates
repositories/  vector store access
tools/         agent tools (charts, images, search, file analysis)
prompts/       prompt templates
db/            memory, loaders and Firebase initialization
jobs/          background worker that refreshes the knowledge base
```

## Tech stack

Python · FastAPI · LangChain · OpenAI (GPT-4o, Whisper, image generation) · Supabase pgvector · FAISS · ChromaDB · Firebase (Firestore, Storage) · Google Drive API · DuckDuckGo search · Render

## Running locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env               # fill in your own keys
# put your Firebase service account JSON outside the repo and point FIREBASE_CREDENTIALS_PATH to it
mkdir -p static/graficos downloads
uvicorn main:app --reload          # API docs at http://127.0.0.1:8000/docs
python jobs/update_vectorstore.py  # optional: refresh the knowledge base
```

Credentials are read only from environment variables; no secret is versioned in this repository.

## What this case demonstrates

- Designing an LLM product around a **business need**, not a demo: grounded answers, memory, files and audio.
- **Layered backend** (routes → services → repositories) that keeps AI logic testable and replaceable.
- **Async background processing** to keep the knowledge base fresh without slowing the API.
- Integrating several **third-party platforms** (OpenAI, Firebase, Supabase, Google Drive) in one coherent service.

---

## 🇧🇷 Resumo em português

API de um **assistente de IA para empresas**: responde com base nos documentos da própria empresa (RAG), lembra a conversa de cada usuário, pesquisa na internet, gera gráficos e imagens, analisa arquivos e transcreve áudio. Feita em Python com FastAPI e LangChain, usando OpenAI, Supabase e Firebase, com um worker que atualiza a base de conhecimento. Foi o backend de um produto real de chat para cliente.

---

## Work with me · Trabalhe comigo

I build backend systems, integrations and AI assistants for companies in Brazil and abroad. **Need something like this for your business?**

📧 [vhstavares@gmail.com](mailto:vhstavares@gmail.com) · 💼 [LinkedIn](https://www.linkedin.com/in/victor-hugo-soares-tavares-642255160/) · 🌐 [V2 Aliança](https://v2alianca.com.br/quem-somos)
