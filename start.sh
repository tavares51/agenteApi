#!/bin/bash
set -e

echo ">> Preparando ambiente..."

mkdir -p static/graficos
mkdir -p downloads

touch static/.keep
touch downloads/.keep

echo ">> Atualizando o vectorstore..."
if ! python3 jobs/update_vectorstore.py; then
    echo "⚠️ Erro ao atualizar vectorstore, continuando com a API mesmo assim..."
fi

echo ">> Iniciando a API..."
exec uvicorn main:app --host 0.0.0.0 --port=$PORT
