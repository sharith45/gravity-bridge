#!/bin/sh
# Peticiones al proxy con curl. Arráncalo antes con `python proxy.py`.
URL="${PROXY_URL:-http://127.0.0.1:8088/v1}"

# Catálogo de modelos.
curl -s "$URL/models"

# Cuentas vinculadas (sin tokens). Las rutas /v1/auth/* no aceptan peticiones de un navegador.
curl -s "$URL/auth/accounts"

# Una respuesta completa, sin streaming.
curl -s "$URL/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{"model": "gemini-3-flash", "messages": [{"role": "user", "content": "Di hola en una frase."}]}'
