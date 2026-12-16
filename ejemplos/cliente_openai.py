"""Ejemplo: el cliente oficial de OpenAI (`pip install openai`) contra el proxy, sin streaming."""
from openai import OpenAI

# El proxy no comprueba la clave, pero el cliente exige una.
cliente = OpenAI(base_url="http://127.0.0.1:8088/v1", api_key="sin-clave")

respuesta = cliente.chat.completions.create(
    model="gemini-3-flash",
    messages=[
        {"role": "system", "content": "Contesta en español y en pocas palabras."},
        {"role": "user", "content": "¿Para qué sirve un proxy compatible con OpenAI?"},
    ],
    reasoning_effort="low",
)

print(respuesta.choices[0].message.content)
# Campos propios del proxy: qué modelo contestó de verdad y si fue uno de relevo.
extra = respuesta.model_extra or {}
print("Contestó:", extra.get("atlas_modelo_real"), "| relevo:", extra.get("atlas_relevo"))
print("Uso:", respuesta.usage)
