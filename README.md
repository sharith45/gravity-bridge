<div align="center">

# Gravity Bridge

**Usa los modelos de Antigravity de Google en tus proyectos de IA, como si fuera la API de OpenAI.**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![API](https://img.shields.io/badge/API-compatible%20con%20OpenAI-412991?logo=openai&logoColor=white)
![Local](https://img.shields.io/badge/escucha-127.0.0.1-8B5CF6)
![Licencia](https://img.shields.io/badge/licencia-MIT-22C55E)

[Qué es](#qué-es) · [Instalación](#instalación) · [Uso sencillo](#uso-sencillo) · [OpenCode](#en-opencode) · [Referencia](docs/referencia.md)

</div>

---

## Qué es

Gravity Bridge es un **proxy local**. Arranca en tu máquina una API igual a la de OpenAI y
contesta con los modelos de **Antigravity** (Gemini, Claude y GPT-OSS) usando tus cuentas de
Google.

```
Tu programa  ──►  http://127.0.0.1:8088/v1  ──►  Antigravity (Google)
```

- **Sin cambiar tu código.** Cualquier cliente de OpenAI sirve: solo cambias la URL.
- **Con modelo por defecto.** Si no pides ninguno, contesta `gemini-3.8-flash`.
- **Varias cuentas.** Si una se queda sin cuota, sigue con la siguiente.

## Instalación

Necesitas Python 3.12 o superior.

```bash
git clone https://github.com/sharith45/gravity-bridge.git
cd gravity-bridge
pip install -r requirements.txt
python proxy.py
```

Después abre **http://127.0.0.1:8088/vincular** y vincula tu cuenta de Google. Si faltan las
credenciales OAuth, esa misma página te las pide y las guarda en el `.env`.

> Otro puerto: `python proxy.py --puerto 9000`

## Uso sencillo

Mandas el mensaje a la URL y el proxy contesta con el modelo por defecto. No hace falta clave
ni modelo.

**Python** (solo `requests`):

```python
import requests

r = requests.post(
    "http://127.0.0.1:8088/v1/chat/completions",
    json={"messages": [{"role": "user", "content": "Hola, ¿quién eres?"}]},
)
print(r.json()["choices"][0]["message"]["content"])
```

**curl:**

```bash
curl http://127.0.0.1:8088/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hola"}]}'
```

**Con el paquete oficial de OpenAI** (`pip install openai`), si quieres elegir el modelo:

```python
from openai import OpenAI

cliente = OpenAI(base_url="http://127.0.0.1:8088/v1", api_key="local")
respuesta = cliente.chat.completions.create(
    model="gemini-3-flash",
    messages=[{"role": "user", "content": "Hola"}],
)
print(respuesta.choices[0].message.content)
```

La lista de modelos está en **http://127.0.0.1:8088/v1/models**.

## En OpenCode

Añade el proveedor a tu `opencode.json`:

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

Vale lo mismo para cualquier programa que acepte una URL base de OpenAI.

## Aviso

> [!WARNING]
> No es un proyecto oficial de Google. Usa una API interna que puede cambiar sin aviso, y
> Google puede deshabilitar una cuenta que lo use. Escucha solo en `127.0.0.1`: no lo
> expongas a internet.

<div align="center">

Hecho por [sharith45](https://github.com/sharith45) · Licencia [MIT](LICENSE)

</div>
