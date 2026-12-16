# Gravity Bridge

**Un proxy local que usa Antigravity de Google como motor y habla la API de OpenAI.**

## Para qué sirve

Casi todas las herramientas de IA saben hablar con la API de OpenAI. Gravity Bridge pone esa
API en tu máquina (`http://127.0.0.1:8088/v1`). Detrás contestan los modelos de Antigravity
(Gemini, Claude y GPT-OSS) con tus cuentas de Google.

Sirve para cualquier proyecto de IA, para OpenCode o para cualquier programa que acepte una
URL base de OpenAI. No hay que cambiar el código: solo cambias la dirección.

Puedes vincular varias cuentas. Si una se queda sin cuota, el proxy sigue con la siguiente.

## Instalación

Necesitas Python 3.12 o superior.

```bash
git clone https://github.com/sharith45/gravity-bridge.git
cd gravity-bridge
pip install -r requirements.txt
```

## Ejecución

```bash
python proxy.py                  # arranca en http://127.0.0.1:8088/v1
python proxy.py --puerto 9000    # en otro puerto
```

Abre `http://127.0.0.1:8088/vincular` y vincula tu cuenta de Google. Si faltan las
credenciales OAuth (`ANTIGRAVITY_CLIENT_ID` y `ANTIGRAVITY_CLIENT_SECRET`), la misma página
te las pide y las guarda en el `.env`. Hay una plantilla en `.env.ejemplo`.

## Uso

Desde Python, con el cliente de OpenAI (`pip install openai`):

```python
from openai import OpenAI

cliente = OpenAI(base_url="http://127.0.0.1:8088/v1", api_key="local")
respuesta = cliente.chat.completions.create(
    model="gemini-3-flash",
    messages=[{"role": "user", "content": "Hola"}],
)
print(respuesta.choices[0].message.content)
```

En OpenCode, añade el proveedor a tu `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "gravity": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Gravity Bridge",
      "options": { "baseURL": "http://127.0.0.1:8088/v1", "apiKey": "local" },
      "models": { "gemini-3-flash": { "name": "Gemini 3 Flash" } }
    }
  }
}
```

La lista de modelos está en `http://127.0.0.1:8088/v1/models`. Todo lo demás está en la
[referencia](docs/referencia.md).

## Aviso

No es un proyecto oficial de Google. Usa una API interna que puede cambiar sin aviso, y Google
puede deshabilitar una cuenta que lo use. Escucha solo en `127.0.0.1`: no lo expongas a
internet.
