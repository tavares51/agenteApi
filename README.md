# 🧠 RAG com FastAPI + LangChain + Gráficos

Este projeto implementa um sistema de **RAG (Retrieval-Augmented Generation)** com suporte a:

- 💬 Respostas conversacionais em **português**
- 📄 Recuperação de contexto via **vetores**
- 📊 Geração automática de **gráficos com matplotlib**
- 📁 Upload e ingestão de documentos
- 🧠 **Memória** conversacional
- 🌐 API robusta via **FastAPI** com suporte a **CORS**
- 📦 Formato de resposta em **Markdown com streaming**

---

## 🚀 Funcionalidades

- ✅ Envio de perguntas com ou sem arquivo
- ✅ Geração de relatórios estruturados com Markdown
- ✅ Criação de gráficos salvos em `/static/graficos/`
- ✅ Respostas com URL ou imagem base64
- ✅ Histórico de conversas com memória
- ✅ Suporte a múltiplas origens via CORS

---

📥 Requisição Exemplo (JSON)
POST /chat
Content-Type: application/json

{
  "question": "Gere um gráfico das tarefas do cronograma.",
  "file_base64": null
}

⚙️ Como Rodar
Instalar dependências

bash
Copiar
Editar
pip install -r requirements.txt
Executar servidor

bash
Copiar
Editar
uvicorn main:app --reload
Acessar

API: http://localhost:8000/docs

Gráficos: http://localhost:8000/static/graficos/







