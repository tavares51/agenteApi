#!/bin/bash

echo ">> Atualizando o vectorstore..."
python3 jobs/update_vectorstore.py || echo "⚠️ Erro ao atualizar vectorstore, continuando..."

echo ">> Garantindo diretório 'static/'..."
mkdir -p static && touch static/.keep

echo ">> Iniciando a API..."
uvicorn main:app --host 0.0.0.0 --port 10000
