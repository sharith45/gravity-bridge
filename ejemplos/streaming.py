"""Ejemplo: respuesta en streaming con el cliente de OpenAI, separando el pensamiento del texto."""
from openai import OpenAI

cliente = OpenAI(base_url="http://127.0.0.1:8088/v1", api_key="sin-clave")

stream = cliente.chat.completions.create(
    model="gemini-3-flash",
    messages=[{"role": "user", "content": "Explica en tres líneas qué es la caché de un prompt."}],
    stream=True,
    # Pide al final un trozo con el uso de tokens.
    stream_options={"include_usage": True},
)

for trozo in stream:
    if trozo.choices:
        delta = trozo.choices[0].delta
        extra = delta.model_extra or {}
        # El pensamiento llega aparte, en `reasoning_content`.
        if extra.get("reasoning_content"):
            print(f"\033[2m{extra['reasoning_content']}\033[0m", end="", flush=True)
        if delta.content:
            print(delta.content, end="", flush=True)
    if trozo.usage:
        print(f"\n\nUso: {trozo.usage}")
        print("Contestó:", (trozo.model_extra or {}).get("atlas_modelo_real"))
