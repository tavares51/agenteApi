#!/bin/bash
set -e

echo ">> Preparando ambiente..."

mkdir -p static/graficos
mkdir -p downloads

touch static/.keep
touch downloads/.keep

echo ">> Iniciando a API..."
exec uvicorn main:app --host 0.0.0.0 --port=$PORT
