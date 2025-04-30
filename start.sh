#!/bin/bash
echo ">> Preparando ambiente..."

mkdir -p static/graficos
mkdir -p downloads

touch static/.keep
touch downloads/.keep

echo ">> Atualizando o vectorstore..."
python3 jobs/update_vectorstore.py || echo "⚠️ Erro ao atualizar vectorstore, continuando..."

echo ">> Iniciando a API..."
uvicorn main:app --host 0.0.0.0 --port=$PORT
