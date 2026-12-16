# Referencia de Gravity Bridge

Todo lo que el proxy acepta y devuelve. Para empezar a usarlo, mira antes el
[LEEME](../README.md).

- [El servidor](#el-servidor)
- [Línea de órdenes](#línea-de-órdenes)
- [Variables de entorno](#variables-de-entorno)
- [Rutas](#rutas)
- [Vincular una cuenta](#vincular-una-cuenta)
- [Dónde se guardan los tokens](#dónde-se-guardan-los-tokens)
- [Cómo elige cuenta y modelo](#cómo-elige-cuenta-y-modelo)
- [Cabeceras propias](#cabeceras-propias)
- [Errores](#errores)
- [Modelos](#modelos)
- [Lo que no admite](#lo-que-no-admite)
- [Lo que hace por su cuenta](#lo-que-hace-por-su-cuenta)
- [Con quién habla](#con-quién-habla)
- [Estructura de la carpeta](#estructura-de-la-carpeta)

---

## El servidor

| | |
|---|---|
| Dirección | `http://127.0.0.1:8088/v1` |
| Interfaz | Solo `127.0.0.1`. Es fija: no hay opción para escuchar en otra |
| Puerto | `8088` por defecto; se cambia con `--puerto` |
| Autenticación | Ninguna. No lee ni comprueba la clave de API de quien llama |
| Cuerpo máximo de una petición | 100 MB |
| CORS | No devuelve cabeceras CORS |

Si ya hay un proxy contestando en ese puerto, no arranca otro: avisa de que ya hay una
instancia activa y termina.

Dependencias: `aiohttp`, `requests` y `python-dotenv` (`requirements.txt`). Los ejemplos de
`ejemplos/` en Python necesitan además `pip install openai`, que el proxy no usa. Se ha usado
con Python 3.12, aiohttp 3.13.5, requests 2.33.1 y python-dotenv 1.0.1.

---

## Línea de órdenes

```
python proxy.py                          # arranca en http://127.0.0.1:8088/v1
python proxy.py --puerto 9000            # otro puerto
python proxy.py servir --puerto 9000     # lo mismo, con la orden explícita

python proxy.py cuentas                  # lista las cuentas (igual que `cuentas --list`)
python proxy.py cuentas --login          # vincula una cuenta: abre el navegador de esta máquina
python proxy.py cuentas --login-sin-navegador   # vincula pegando la dirección de vuelta de Google
python proxy.py cuentas --switch <correo o parte del correo>   # cambia la cuenta activa
python proxy.py cuentas --rotate         # pasa a la siguiente cuenta viva
python proxy.py cuentas --help           # ayuda de la gestión de cuentas
```

| Opción de `cuentas` | Formas cortas | Qué hace |
|---|---|---|
| `--list` | `-l` | Lista las cuentas guardadas y su estado. Es lo que hace sin opción |
| `--login` | `-a`, `--add` | Vincula una cuenta de Google |
| `--login-sin-navegador` | | Vincula sin abrir navegador aquí: imprime la dirección de Google y espera a que pegues la dirección a la que te devolvió |
| `--switch <correo>` | `-s` | Cambia la cuenta activa. Vale una parte del correo |
| `--rotate` | `-r` | Pasa a la siguiente cuenta viva |

- `cuentas` pasa sus opciones tal cual a `modulos/antigravity_bridge/oauth_auth.py`, que
  también se puede lanzar directamente: `python modulos/antigravity_bridge/oauth_auth.py --login`.
- `python proxy.py` usa siempre el `core/` y el `modulos/` de su propia carpeta, se lance desde
  donde se lance.
- La gestión de cuentas funciona con el servidor en marcha: el servidor relee el fichero de
  tokens en cada petición.
- Quitar una cuenta y leer la cuota no tienen orden propia: van por HTTP
  ([rutas de cuentas](#rutas-de-cuentas)).

---

## Variables de entorno

Solo se leen dos, y en el momento de usarlas:

| Variable | Por defecto | Para qué |
|---|---|---|
| `ANTIGRAVITY_CLIENT_ID` | vacío | Id del cliente OAuth de Google. Sin él no se vincula ni se renueva ninguna cuenta |
| `ANTIGRAVITY_CLIENT_SECRET` | vacío | Secreto de ese mismo cliente |

- Este repositorio no distribuye esos valores.
- Si falta alguna en el entorno, se carga el `.env` de la raíz de la carpeta. Lo que ya esté
  definido en el entorno del sistema tiene prioridad sobre el fichero. Un `.env` creado o
  editado con el proxy en marcha se lee sin reiniciar.
- La página [`/vincular`](#desde-el-navegador) las pide y las guarda en ese `.env` cuando faltan.
- Si siguen faltando, vincular y renovar fallan con este mensaje: «Faltan ANTIGRAVITY_CLIENT_ID
  y ANTIGRAVITY_CLIENT_SECRET en el .env: sin ellas el proxy de Antigravity no puede vincular
  ni renovar cuentas de Google.»
- Una cuenta ya vinculada sigue funcionando mientras su token esté vigente (alrededor de una
  hora). Renovarlo necesita las dos variables.
- No hay variable para el puerto ni para la interfaz.

---

## Rutas

Todas bajo `/v1`.

| Ruta | Para qué |
|---|---|
| [`GET /v1/models`](#get-v1models) | Catálogo de modelos |
| [`POST /v1/chat/completions`](#post-v1chatcompletions) | Conversación |
| [`POST /v1/images/generations`](#post-v1imagesgenerations) | Generar una imagen |
| [`GET /v1/auth/accounts`](#get-v1authaccounts) | Cuentas vinculadas y su estado |
| [`POST /v1/auth/switch`](#post-v1authswitch) | Cambiar la cuenta activa |
| [`POST /v1/auth/rotate`](#post-v1authrotate) | Pasar a la siguiente cuenta viva |
| [`POST /v1/auth/quitar`](#post-v1authquitar) | Quitar una cuenta |
| [`GET` y `POST /v1/auth/cuota`](#get-y-post-v1authcuota) | Cuota de cada cuenta |
| [`POST /v1/auth/vincular`](#por-http) y sus tres rutas | Vincular una cuenta por HTTP |
| `POST /v1/auth/login` | Retirada: responde 410 y remite a la página `/vincular`, a `/v1/auth/vincular` o a `--login` |
| `GET /vincular` | La página para ver las cuentas y vincular una desde el navegador (ver [Desde el navegador](#desde-el-navegador)) |

Cualquier otra ruta (`/v1/completions`, `/v1/embeddings`, `/v1/responses`, `/v1/audio/*`,
`/v1/files`, `/v1/moderations`) responde 404.

### `GET /v1/models`

Devuelve el catálogo fijo de [modelos](#modelos). No consulta a Google, así que no dice qué
modelos tiene de verdad cada cuenta: eso lo da [`/v1/auth/cuota`](#get-y-post-v1authcuota).

```json
{"object": "list", "data": [
  {"id": "gemini-3-flash", "object": "model", "created": 0, "owned_by": "google-antigravity",
   "context_window": 1048576, "max_output_tokens": 65536, "has_reasoning": true, "family": "gemini"}
]}
```

`created` es la hora de la consulta.

### `POST /v1/chat/completions`

**Campos del cuerpo que lee**

| Campo | Por defecto | Notas |
|---|---|---|
| `model` | `gemini-3.8-flash` | También acepta nombres fuera del catálogo: se pasan a Google |
| `messages` | `[]` | Ver «Mensajes» |
| `stream` | `false` | Respuesta por SSE |
| `stream_options.include_usage` | `false` | Añade un trozo final con el uso de tokens |
| `temperature` | `0.7` | |
| `max_tokens` o `max_completion_tokens` | El máximo del modelo | Sin ellos, o con un valor ≤ 0, se aplica el máximo. Un valor mayor que el máximo se recorta |
| `tools` | — | Ver «Herramientas» |
| `reasoning_effort` | El nivel propio del modelo | Ver «Pensamiento» |

**Pensamiento.** Se lee de `reasoning_effort`, de `extra_body.reasoning_effort` o de
`extra_body.thinking_level`, en ese orden.

| Valor | Efecto |
|---|---|
| `low`, `medium`, `high` | Ese nivel |
| `none`, `false`, `off`, `0` | Lo apaga |
| Sin valor | El nivel por defecto del modelo |

Los modelos que siempre piensan (3.8 Flash, Hydrogen y 3 Flash) no se pueden apagar: con
`none` se les pide el nivel `low`.

**Mensajes.** Roles admitidos: `system`, `user`, `assistant` (o `model`) y `tool`.

- `content` puede ser un texto o una lista de partes `text` e `image_url` (o `image`).
- Solo las imágenes con forma `data:<mime>;base64,…` se mandan como imagen. Una URL `http` no
  se descarga: se convierte en el texto `[Imagen: <url>]`.
- Los `system` del principio forman la instrucción de sistema. Un `system` a mitad de la
  conversación se añade como texto «[Instrucción del sistema]» al turno de usuario.
- Un mensaje de usuario puede llevar el campo propio `cortes_de_cache: [posiciones]` (solo con
  Gemini): el texto se parte en esas posiciones en turnos separados por el acuse
  `{"anotado": true}`, para que la caché del prompt reaproveche lo anterior al corte.

**Herramientas.** `tools` va en formato OpenAI (`{"type": "function", "function": {…}}`) o
con `functionDeclarations`.

- Las llamadas del modelo salen como `tool_calls`. `arguments` es siempre JSON en texto.
- En el historial, los `tool_calls` del asistente y los mensajes `tool` se envían a Google
  como **texto** («Action: nombre(args)» y «Tool Result [nombre]: …»), no como llamadas
  nativas.

**Respuesta sin streaming.** Un objeto `chat.completion`:

| Campo | Contenido |
|---|---|
| `model` | El modelo **pedido**, no el que contestó |
| `choices[0].message.content` | El texto. `null` si solo hubo llamadas a herramientas |
| `choices[0].message.reasoning_content` | El pensamiento, si lo hubo |
| `choices[0].message.tool_calls` | Las llamadas a herramientas, si las hubo |
| `choices[0].finish_reason` | Ver más abajo |
| `usage` | Ver más abajo |
| `atlas_modelo_real` | Modelo de backend que contestó |
| `atlas_relevo` | `true` si no contestó el primero de la cadena |
| `atlas_huella_cache` | Huella corta del cuerpo enviado a Google |

**Respuesta con streaming.** SSE: líneas `data: …` y, al final, `data: [DONE]`.

1. Trozos `chat.completion.chunk`. Cada `delta` lleva una de tres cosas: texto en `content`;
   pensamiento en `reasoning_content` (repetido en `thought` y `thinking`); o un `tool_calls`.
2. Un trozo con `delta` vacío y el `finish_reason`.
3. Con `include_usage`: un trozo con `choices: []`, `usage`, `atlas_modelo_real`,
   `atlas_relevo` y `atlas_huella_cache`.
4. `data: [DONE]`.

Si algo falla cuando ya se envió parte de la respuesta, llega un trozo con
`finish_reason: "length"` y después `data: {"error": …}`. Si falla antes de enviar nada, la
respuesta es un JSON de [error](#errores) normal.

**`finish_reason`**

| Valor | Cuándo |
|---|---|
| `tool_calls` | Hubo llamadas a herramientas |
| `length` | Google acabó por `MAX_TOKENS` |
| `content_filter` | Google acabó por `SAFETY`, `RECITATION`, `PROHIBITED_CONTENT`, `BLOCKLIST`, `SPII`, `IMAGE_SAFETY` o `LANGUAGE` |
| `stop` | Cualquier otro caso |

**`usage`**

| Campo | Contenido |
|---|---|
| `prompt_tokens` | Tokens de entrada |
| `completion_tokens` | Tokens de salida, **incluido el pensamiento** |
| `total_tokens` | Total |
| `prompt_tokens_details.cached_tokens` | Tokens servidos desde la caché del prompt de Google |
| `prompt_cache_hit_tokens` | Lo mismo, con otro nombre |
| `completion_tokens_details.reasoning_tokens` | Tokens de pensamiento |

La caché del prompt la aplica Google sola. Si Google no manda el uso, el proxy lo **estima** a
4 caracteres por token, y entonces no hay campos de caché.

### `POST /v1/images/generations`

Solo lee `prompt`. Ignora `n`, `size` y `response_format`.

```json
{"created": 0, "data": [{"b64_json": "…", "revised_prompt": "<el mismo prompt>"}]}
```

Cómo la genera:

1. Pide la imagen a Google con el modelo `gemini-3.1-flash-image`, con cada cuenta viva,
   empezando por la activa y sin cambiarla. Tiene hasta 90 segundos en total.
2. **Si Google no da imagen, manda el `prompt` a un servicio de terceros: Pollinations
   (`image.pollinations.ai`).** El texto viaja en la dirección de la petición. Pide una imagen
   de 1024 × 1024 y deja al menos 46 segundos entre una petición y la siguiente; si el servicio
   responde 402, 429 o un 5xx, lo reintenta una vez.

El paso 2 ocurre también sin ninguna cuenta vinculada.

| Estado | Cuerpo |
|---|---|
| 400 | `{"error": {"message": "Invalid JSON", "type": "invalid_request_error"}}` |
| 400 | `{"error": {"message": "prompt is required", "type": "invalid_request_error"}}` |
| 500 | `{"error": {"message": "Error generando imagen: …", "type": "image_generation_error"}}` |

### Rutas de cuentas

Todo lo que cuelga de `/v1/auth/` tiene una protección común:

- Si la petición trae la cabecera `Origin`, o `Sec-Fetch-Site` con un valor distinto de `none`
  (lo que mandan los navegadores), responde **403**.
- Los `POST` deben llevar `Content-Type: application/json`, o responde **403**.

Las respuestas nunca llevan tokens, pero sí los correos completos de las cuentas. Si falla la
lectura o la escritura del fichero de tokens, responden 500 con `{"error": "…"}`.

#### `GET /v1/auth/accounts`

```json
{"activa": null, "total": 0, "cuentas": [], "ninguna_puede": "", "contesta": null}
```

Campos de cada elemento de `cuentas`:

| Campo | Contenido |
|---|---|
| `id`, `email` | El correo de la cuenta (el id es el correo) |
| `name` | Nombre de la cuenta |
| `activa` | Si es la cuenta activa |
| `expira_en_segundos`, `token_vigente` | Vigencia del token de acceso |
| `deshabilitada` | Google la deshabilitó. Trae además `deshabilitada_desde` y `motivo_deshabilitada` |
| `por_verificar` | Google pide verificarla. Trae además `por_verificar_desde`, `motivo_verificacion` y, si Google la dio, `url_verificacion` |
| `sin_cuota_hasta` | Hasta cuándo está sin cuota la cuenta entera, o `null` |
| `sin_cuota_por_modelo` | `[{modelo, hasta, desde}]` |
| `sin_capacidad` | `[{modelo, desde}]` |
| `se_puede_quitar`, `porque_no_se_quita`, `ultima_viva` | Si se puede quitar y, si no, por qué |

`url_verificacion` lleva un token de Google: no la compartas. `contesta` es el último modelo
que contestó a una petición de rol `conversational` (`{modelo, elegido, relevo, por, hace_s}`),
o `null`; ver [`X-Atlas-Rol`](#cabeceras-propias).

#### `POST /v1/auth/switch`

Cuerpo: `{"account": "<correo o parte>"}`. También vale `email` o `id` en lugar de `account`.
Con `"exacta": true` solo coincide el id entero.

| Estado | Respuesta |
|---|---|
| 200 | `{success: true, activa, message}` |
| 400 | Falta `account`, o el JSON no es válido |
| 404 | Ninguna cuenta coincide |
| 409 | La cuenta está deshabilitada o por verificar |

#### `POST /v1/auth/rotate`

Cuerpo: `{}`. Responde `{success: true, activa, message}`, o `{success: false, message}` si
solo hay una cuenta o no queda otra viva.

#### `POST /v1/auth/quitar`

Cuerpo: `{"account": "<id exacto>", "ultima_confirmada": true}` (el segundo campo es opcional).

- No quita la cuenta activa ni la única que hay.
- La última cuenta viva solo se quita con `ultima_confirmada: true`.
- Antes de quitarla guarda una copia, **con sus tokens**, en
  `datos/antigravity_cuentas_quitadas/`. Si la copia falla, no la quita.

| Estado | Respuesta |
|---|---|
| 200 | `{success: true, quitada, copia, message}` |
| 400 | Falta `account`, o el JSON no es válido |
| 409 | `{success: false, error, falta_confirmar_ultima}` |

#### `GET` y `POST /v1/auth/cuota`

Parámetros, en la dirección:

| Parámetro | Valores | Efecto |
|---|---|---|
| `leer` | `nada` (por defecto), `activa`, `todas` | De qué cuentas se pide la cuota a Google |
| `forzar` | `1` (también `true` o `si`) | Baja la caché de 90 s a 15 s |
| `preferido` | Un modelo | El modelo que encabeza `cadena` y decide `principal` |

- **`GET`** solo admite `leer=nada`: devuelve lo ya leído, sin ir a Google. Con `leer=activa`
  o `leer=todas` responde **405**.
- **`POST`** consulta a Google las cuentas pedidas.
- Con `leer=todas&forzar=1` hace además una prueba de vida a las cuentas de reserva (genera un
  texto mínimo), como mucho una vez cada 10 minutos por cuenta, y vuelve a probar en el acto
  las que están por verificar.

```json
{"activa": "<id>", "principal": "gemini", "cadena": ["<modelo>", "…"],
 "cuentas": {"<id>": {"ok": true, "motivo": "", "leida_hace_s": 0.0,
                      "familias": {"gemini": {"fraccion": 1.0, "reinicio": null, "modelo": "<modelo>"}},
                      "modelos": {"<modelo de backend>": {"fraccion": 1.0, "reinicio": null, "nombre": ""}}}}}
```

`fraccion` va de 0 a 1; `null` significa «sin dato», no cero. Las cuentas deshabilitadas no
aparecen.

---

## Vincular una cuenta

### Por la línea de órdenes

`python proxy.py cuentas --login` hace esto:

1. Comprueba que existen `ANTIGRAVITY_CLIENT_ID` y `ANTIGRAVITY_CLIENT_SECRET`. Si no, termina
   con el mensaje de [Variables de entorno](#variables-de-entorno), sin abrir nada.
2. Genera PKCE (S256) y un `state` aleatorio.
3. Abre un servidor de retorno en `127.0.0.1:51121`, ruta `/oauth-callback`. Si el puerto
   está ocupado, falla y lo dice. La URI de retorno es `http://localhost:51121/oauth-callback`.
4. Abre el navegador de **esta misma máquina** en `accounts.google.com`, con selector de
   cuenta y pantalla de permisos. La dirección no se imprime. Si no puede abrir el navegador,
   falla.
5. Espera hasta 5 minutos. Solo acepta la vuelta que trae su `state`.
6. Canjea el código en `oauth2.googleapis.com/token`. Rechaza la vinculación si Google no da
   un permiso duradero, si falta el permiso `cloud-platform` (hay que dejar todas las casillas
   marcadas) o si no se sabe de qué correo es.
7. Hace una prueba de vida: una generación mínima con `gemini-3.1-flash-lite` (8 segundos). Si
   Google responde 403 `TOS_VIOLATION`, la cuenta se guarda pero queda **apartada**.
8. Guarda la cuenta. Pasa a activa solo si no hay otra activa viva; si no, queda de reserva.

Permisos que pide: `cloud-platform`, `userinfo.email`, `userinfo.profile`, `cclog`,
`experimentsandconfigs` y `aicode`.

Volver a vincular una cuenta deshabilitada la desmarca solo si la prueba de vida consigue
generar texto.

### Desde el navegador

Con el proxy en marcha, `http://127.0.0.1:<puerto>/vincular` es una página del propio proxy.
Muestra las cuentas con el correo tapado, cuál es la activa y el estado de cada una (lista,
deshabilitada por Google, por verificar, sin cuota), y el resultado de la última vinculación.

| Qué haces | Qué pasa |
|---|---|
| Faltan las credenciales OAuth | La página muestra un formulario con un campo por cada variable que falte. «Guardar» las escribe en el `.env` (lo crea si no existe y conserva lo demás) y valen al momento |
| Pulsas «Vincular cuenta de Google» (con cuentas, «Vincular otra cuenta») | El proxy abre una escucha temporal en `127.0.0.1:51121` (5 minutos) y te manda a Google. Con la casilla «Usarla ya como activa», la cuenta nueva pasa a ser la activa |
| Eliges la cuenta y vuelves | La escucha recoge la vuelta, canjea, prueba que la cuenta genera y la guarda. La página dice «Cuenta vinculada» o el motivo. La cuenta sirve sin reiniciar |
| Google te deja en una dirección que no carga | El navegador está en otra máquina. Vuelve a `/vincular` y pega esa dirección entera (o solo el valor de `code`) en el campo |
| Pulsas «Cancelar» | Se cierra la escucha y se anula la vinculación |

Las credenciales, desde la página:

- Solo se aceptan las que faltan. Una ya definida, en el entorno o en el `.env`, no se cambia
  desde aquí: responde 409.
- Cada valor: de 1 a 512 caracteres ASCII visibles, sin espacios ni `= # " ' ` $ \`. Si alguno
  no vale, responde 400 y no escribe nada.
- Los valores no vuelven a la página ni van al registro; el registro solo anota los nombres.

Otros casos de error: si el puerto 51121 ya está en uso responde 409 y no pisa la otra vinculación; una dirección
pegada que es de otra vinculación se rechaza sin canjear; a los 5 minutos sin vuelta, la
vinculación caduca.

La página está pensada para un navegador, así que se protege sola:

- Nada cambia por abrir una dirección: guardar las credenciales, empezar, pegar y cancelar son `POST`.
- Solo se atiende con `Host` igual a `127.0.0.1:<puerto>` o `localhost:<puerto>`. Por un túnel
  SSH hay que usar el mismo puerto a los dos lados.
- Los `POST` tienen que venir de la propia página (mismo origen) y traer el testigo que la
  página lleva dentro. El resto recibe un 403.
- No enseña tokens, ni el código de Google, ni correos completos.

### Por HTTP

Para quien integre el flujo en su propio programa. **El servidor no escucha en el 51121**:
quien pide la vinculación abre la `url` en un navegador, recoge él mismo la vuelta en
`localhost:51121/oauth-callback` y le trae el código al proxy. El verificador PKCE no sale del
proxy.

| Ruta | Cuerpo | Respuesta |
|---|---|---|
| `POST /v1/auth/vincular` | `{destino, activar?, login_hint?}` | `{ok: true, state, url, caduca_en, plazo_seg: 600, puerto: 51121, ruta: "/oauth-callback"}` |
| `POST /v1/auth/vincular/canjear` | `{state, destino, code}` o `{state, destino, error}` | El resultado del canje |
| `POST /v1/auth/vincular/cancelar` | `{state}` o `{destino}` | `{ok: true, canceladas}`; 400 sin ninguno de los dos |
| `GET /v1/auth/vincular` | — | `{pendientes: [{destino, caduca_en, huella}], ultimas: […]}`, sin `state`, código ni tokens |

**`POST /v1/auth/vincular`**

| Campo | Valores |
|---|---|
| `destino` | Identificador de quien recoge el código: de 1 a 64 caracteres `[A-Za-z0-9_.:-]` |
| `activar` | `"si_hace_falta"` (por defecto: activa solo si no hay otra viva), `true` o `false` |
| `login_hint` | Un correo, para que Google lo proponga |

Errores: 400 con `codigo` igual a `destino`, `activar`, `login_hint` o `credenciales`; 429 con
`codigo: "demasiadas"` (como mucho hay 3 vinculaciones pendientes). Una nueva para el mismo
`destino` sustituye a la anterior. El plazo para canjear es de 10 minutos.

**`POST /v1/auth/vincular/canjear`**

| Estado | `codigo` | Significado |
|---|---|---|
| 400 | `state` | Falta el `state` o está mal formado |
| 404 | `desconocida` | Ya se usó, caducó o el proxy se reinició |
| 403 | `otro_destino` | La pidió otro `destino` |
| 200 | Los de la tabla siguiente | Mira `ok` |

Cada código se canjea una sola vez. El resultado trae `ok`, `codigo`, `motivo`, `cuenta` y
`huella` (un hash corto del `state`). Si la cuenta se guardó, trae también `activa`, `nueva`,
`vivas`, `era_deshabilitada` y `usa_gcp_tos`.

| `codigo` | `ok` | Qué pasó |
|---|---|---|
| `vinculada` | `true` | Cuenta guardada, activa o de reserva |
| `deshabilitada` | `false` | Guardada, pero Google la tiene bloqueada: queda apartada |
| `sin_comprobar` | `false` | Estaba deshabilitada y la prueba no confirmó que ya genere: sigue apartada |
| `caducada` | `false` | Pasaron los 10 minutos |
| `cancelada_en_google` | `false` | Se canceló el permiso en la página de Google |
| `plazo_agotado` | `false` | Se acabó el plazo sin volver de Google |
| `google` | `false` | Google no dio el permiso o no hizo el canje |
| `sin_codigo` | `false` | No llegó el código de Google |
| `credenciales` | `false` | Faltan las variables del cliente OAuth |
| `red` | `false` | No se pudo hablar con Google |
| `codigo_usado` | `false` | Google dice que el código ya se usó o caducó |
| `sin_refresh` | `false` | Google no dio un permiso duradero |
| `faltan_permisos` | `false` | Falta el permiso `cloud-platform` |
| `sin_correo` | `false` | Google no dijo de qué cuenta es el permiso |
| `no_guardada` | `false` | No se pudo escribir el fichero de tokens |
| `interno` | `false` | El canje falló dentro del proxy |

En `ultimas` de `GET /v1/auth/vincular` aparecen además `sustituida` y `cancelada`.

---

## Dónde se guardan los tokens

| Fichero | Qué guarda |
|---|---|
| `modulos/antigravity_bridge/antigravity_tokens.json` | Las cuentas: `access_token`, `refresh_token`, `id_token`, correo y nombre de cada una, cuál es la activa y sus marcas de estado |
| `datos/antigravity_cuentas_quitadas/` | Una copia de cada cuenta quitada, con sus tokens |

- Los dos están **en claro** y los dos están en el `.gitignore`.
- El fichero de tokens se escribe de forma atómica (un temporal que luego lo sustituye).
- Permisos: en Linux y macOS el fichero de tokens queda en 600, la carpeta de copias en 700 y
  cada copia en 600. En Windows el fichero de tokens hereda los de su carpeta, y la carpeta de
  copias se intenta dejar solo para el usuario.
- El candado que protege el fichero es de hilos, no entre procesos. Si la línea de órdenes y
  el servidor escriben a la vez, gana la última escritura.
- `datos/` se crea al quitar la primera cuenta.

---

## Cómo elige cuenta y modelo

### La cuenta

Hay una cuenta **activa**. Cada petición usa la activa, salvo en estos casos:

**Apartadas.** Una cuenta `deshabilitada` (Google responde 403 con `TOS_VIOLATION` o con el
texto «has been disabled in this account») o `por_verificar` (403 o 401
`VALIDATION_REQUIRED`) no se elige nunca. Si la activa queda apartada, el proxy pasa solo a la siguiente viva. No se
borran:

- Una deshabilitada se recupera volviéndola a vincular, si Google ya deja generar con ella.
- Una por verificar se vuelve a probar sola cada hora, y vuelve al uso cuando genera.

**Sin cuota.** Con un 429, un 503 sin marca de capacidad, `RESOURCE_EXHAUSTED` o
`UNAVAILABLE`:

- Se apunta la cuenta **para ese modelo** hasta la hora que diga Google. Si no la dice, 15
  minutos. El tope es de 7 días. Queda guardado en el fichero de tokens.
- La activa **rota** a la siguiente cuenta viva y se repite el mismo modelo, hasta haberlas
  probado todas.
- Con una hora lejana, se vuelve a probar una vez cada 15 minutos.
- La marca se borra cuando ese modelo responde bien, o cuando una lectura de cuota dice que
  hay.

**Sin capacidad.** Con un 503 `MODEL_CAPACITY_EXHAUSTED`, «No capacity available»,
`PREFILL_QUEUE_OVERLOADED`, `PREFILL_QUEUE_PREEMPTED`, o un 500, 502 o 504:

- Primero se prueba el otro endpoint con la misma cuenta.
- Después, el mismo modelo con otras cuentas, **sin cambiar la activa**. Si una de ellas
  contesta el modelo pedido, pasa a ser la activa.
- Si todos los endpoints de una cuenta dan marca de capacidad, el par (cuenta, modelo) queda
  apuntado y no se le vuelve a pedir. Una comprobación de fondo lo prueba cada 10 minutos, y
  la marca caduca a las 6 horas.

**Otros rechazos.** Con un 401, o con un 403 que no sea de condiciones de uso ni de
verificación (en un modelo que no sea Claude ni GPT-OSS), se prueba el modelo con otra cuenta;
si contesta, esa pasa a ser la activa.

**Orden de las candidatas.** Primero las que no están sin cuota ni sin capacidad para ese
modelo; después las de mayor cuota conocida (la leída en `/v1/auth/cuota`); por último, el
orden de rotación.

### El modelo: la cadena de relevo

La cadena es el modelo pedido y, después, sin repetir el mismo modelo de backend:

```
gemini-3.8-flash-tiered → gemini-3-flash → gemini-3.5-flash-lite → gemini-3.1-flash-lite
```

Por ejemplo, para `claude-sonnet-4-6`:

```
claude-sonnet-4-6 → gemini-3.8-flash-tiered → gemini-3-flash → gemini-3.5-flash-lite → gemini-3.1-flash-lite
```

Se pasa al siguiente cuando:

- Ninguna cuenta tiene cuota o capacidad para el modelo.
- Google responde 404. La excepción son los nombres que todavía no existen: `gemini-4-argon`,
  `claude-opus-5-5`, `claude-sonnet-5-5` y `3.8-flash-lite`.
- Un modelo de relevo responde 400, 403 o 404.
- Un modelo de terceros (Claude, GPT-OSS) responde 403: el plan de la cuenta no lo incluye.
- Google avisa de que el modelo está retirado.
- La respuesta llega vacía: sin texto ni llamada, salvo que acabara por el tope de tokens o
  por seguridad.
- Hay silencio o un fallo de red tras reintentar.

**No** se releva con un 400 del modelo pedido (es un fallo de la petición) ni cuando ya se ha
emitido texto.

### Plazos

| Plazo | Valor |
|---|---|
| Para que algún modelo de la cadena empiece a contestar | 90 s. Con `X-Atlas-Plazo: N`, N − 30 s, con un mínimo de 10 s |
| Silencio tras el primer trozo, en streaming | 35 s |
| Espera de las cabeceras en cada intento | 30 s + 15 s por cada 100.000 tokens de petición, repartidos para que dé tiempo a probar el resto de la cadena (mínimo 8 s por modelo) |
| Con el stream abierto, sin recibir bytes | 180 s |

### Qué modelo contestó

- La cabecera `X-Atlas-Modelo-Real` y el campo `atlas_modelo_real` dan el nombre de backend
  del modelo que contestó. En streaming, la cabecera es la del primer trozo.
- `atlas_relevo` es `true` si no contestó el primero de la cadena.
- El campo `model` repite siempre el modelo pedido.
- Los nombres retirados se sirven con su sucesor: `atlas_modelo_real` lo dice.

---

## Cabeceras propias

**Las que entiende**, en `POST /v1/chat/completions`:

| Cabecera | Efecto |
|---|---|
| `X-Atlas-Plazo: <segundos>` | Lo que espera quien llama. La cadena de relevo dura eso menos 30 s (mínimo 10 s) |
| `X-Atlas-Rol: <texto>` | Rol de quien pide, hasta 40 caracteres. Ver abajo |
| `X-Atlas-Renovacion: 1` | Renovación de la caché del prompt: sin relevo de cuenta ni de modelo, y sin margen de pensamiento. Pensada para mandarla con `max_tokens: 1`; el proxy no lo fuerza. Sin streaming, su error trae `error.capacidad` (booleano) y `error.motivo`. Si va bien, no se escribe en el registro |
| `X-Atlas-Huella: <huella>` | Junto a `X-Atlas-Renovacion`: si el cuerpo que saldría hacia Google no tiene esa huella (el `atlas_huella_cache` de la respuesta original), no se manda |

**`X-Atlas-Rol`.** Decide qué peticiones pueden dejar como activa a una cuenta prestada que
contestó: las de rol `conversational`; las que no llevan rol, mientras no haya habido ninguna
`conversational`; y las que piden el mismo modelo que la última `conversational`. La rotación
por falta de cuota cambia la activa sea cual sea el rol. El campo `contesta` de
`/v1/auth/accounts` solo se rellena con peticiones de rol `conversational`.

**Las que devuelve:**

| Cabecera | Cuándo |
|---|---|
| `X-Request-Id` | En las respuestas de chat: 8 caracteres hexadecimales. También va en `error.request_id`. No va en la respuesta de JSON inválido |
| `X-Atlas-Modelo-Real` | En las respuestas de chat que salen bien |
| `Retry-After` | En los errores 429 y 503, si Google dijo cuánto falta. También va en `error.retry_after` |

---

## Errores

Los errores de chat tienen esta forma:

```json
{"error": {"message": "…", "type": "antigravity_sin_cuentas", "code": 500,
           "retryable": false, "request_id": "…"}}
```

**`error.type`**

| Tipo | Cuándo | `retryable` |
|---|---|---|
| `antigravity_sin_cuentas` | No hay ninguna cuenta vinculada. Responde sin tocar la red | `false` |
| `antigravity_deshabilitadas` | Google deshabilitó todas las cuentas | `false` |
| `antigravity_ninguna_cuenta` | Ninguna cuenta puede contestar y alguna pide verificación | `false` |
| `antigravity_cadena_agotada` | Se recorrió la cadena de relevo entera, o se acabó su plazo | `false` |
| `antigravity_error` | Cualquier otro fallo | Depende del código |

`retryable` es también `false` cuando Google rechazó la petición con 400, 401, 403 o 404.

**`error.code` y estado HTTP**

| Código | Cuándo |
|---|---|
| 503 | Ninguna cuenta puede contestar |
| 429 | El error habla de cuota (`429`, `resource_exhausted`, `quota`) |
| 404 | El modelo no existe en Google |
| 400 | Google rechazó la petición |
| 503 | Google está saturado |
| 500 | El resto, incluido «no hay ninguna cuenta vinculada» |

**Otros**

| Estado | Dónde | Cuerpo |
|---|---|---|
| 400 | Chat, con JSON inválido | Texto plano: «JSON inválido: …» |
| 400 | Imágenes | `invalid_request_error` |
| 500 | Imágenes | `image_generation_error` |
| 403 | `/v1/auth/*` | `{"error": "…"}`: petición de navegador, o `POST` sin `Content-Type: application/json` |
| 405 | `GET /v1/auth/cuota` con `leer` distinto de `nada` | `{"error": "…"}` |
| 410 | `POST /v1/auth/login` | Ruta retirada |

Algunos mensajes nombran pantallas de Atlas («Ajustes → Proxy de Antigravity», «Ajustes →
Modelos»). El equivalente aquí es `python proxy.py cuentas --login` y las rutas `/v1/auth/*`:
está explicado en el [LEEME](../README.md#de-dónde-viene).

---

## Modelos

Los 33 nombres que devuelve `GET /v1/models`. «Se sirve con» es el modelo al que se pide de
verdad en Google. Sin `max_tokens`, se aplica la salida máxima de la tabla.

| Id | Familia | Contexto | Salida máx. | Razona | Se sirve con | Retirado |
|---|---|---|---|---|---|---|
| `gemini-3.1-flash-lite` | gemini | 1.048.576 | 8.192 | sí | `gemini-3.1-flash-lite` | |
| `gemini-3.5-flash-lite` | gemini | 1.048.576 | 65.535 | sí | `gemini-3.5-flash-lite` | |
| `gemini-3.6-flash` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-2.5-pro` | gemini | 1.048.576 | 32.768 | sí | `gemini-2.5-pro` | |
| `gemini-3.8-flash` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | |
| `gemini-3.8-flash-high` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.8-flash-medium` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.8-flash-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.8-flash-tiered` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | |
| `gemini-4-hydrogen-high` | gemini | 1.048.576 | 65.536 | sí | `gemini-4-hydrogen-high` | |
| `gemini-4-hydrogen-medium` | gemini | 1.048.576 | 65.536 | sí | `gemini-4-hydrogen-medium` | |
| `gemini-4-hydrogen-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-4-hydrogen-low` | |
| `gemini-4-hydrogen-xhigh` | gemini | 1.048.576 | 65.536 | sí | `gemini-4-hydrogen-xhigh` | |
| `gemini-3.7-flash` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.7-flash-high` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.7-flash-medium` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.7-flash-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.6-flash-high` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.6-flash-medium` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.6-flash-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.1-pro` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.1-pro-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.1-pro-high` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `claude-sonnet-4-6` | claude | 250.000 | 64.000 | sí | `claude-sonnet-4-6` | |
| `claude-opus-4-6-thinking` | claude | 250.000 | 64.000 | sí | `claude-opus-4-6-thinking` | |
| `gpt-oss-120b-medium` | gpt-oss | 131.072 | 32.768 | sí | `gpt-oss-120b-medium` | |
| `gemini-pro-agent` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3-flash-agent` | gemini | 1.048.576 | 65.536 | sí | `gemini-3-flash` | sí |
| `gemini-3-flash` | gemini | 1.048.576 | 65.536 | sí | `gemini-3-flash` | |
| `gemini-3.1-flash-image` | gemini | 65.536 | 65.536 | no | `gemini-3.1-flash-image` | |
| `gemini-3.5-flash-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-3.5-flash-extra-low` | gemini | 1.048.576 | 65.536 | sí | `gemini-3.8-flash-tiered` | sí |
| `gemini-2.5-flash` | gemini | 1.048.576 | 8.192 | sí | `gemini-3.1-flash-lite` | |

- Los marcados como retirados siguen en el catálogo para no romper a quien los tenga elegidos:
  los contesta su sucesor.
- El proxy acepta también nombres que no están en el catálogo. Se pasan a Google tal cual o
  según sus reglas de nombres (por ejemplo `gemini-4-argon-*`, `claude-opus-5-5-*`,
  `claude-sonnet-5-5-*` o `gemini-3.8-flash-lite`).
- Qué modelos tiene de verdad cada cuenta, y cuánta cuota le queda, lo dice
  `POST /v1/auth/cuota?leer=todas`.

---

## Lo que no admite

De la API de OpenAI:

- **Parámetros que se ignoran sin error:** `n`, `top_p`, `stop`, `response_format` (y el JSON
  estricto), `tool_choice`, `parallel_tool_calls`, `seed`, `logprobs`, `presence_penalty`,
  `frequency_penalty` y `user`.
- **Imágenes por URL `http`:** van como texto, no se descargan.
- **Audio:** no.
- **Rutas que no existen** (404): `/v1/completions`, `/v1/embeddings`, `/v1/responses`,
  `/v1/audio/*`, `/v1/files` y `/v1/moderations`.
- **En imágenes:** `n`, `size` y `response_format` se ignoran; la respuesta es siempre
  `b64_json`.
- **Historial de herramientas:** los `tool_calls` anteriores no viajan como llamadas nativas,
  sino como texto.

Del propio proxy:

- No autentica las peticiones y solo escucha en `127.0.0.1`.
- Las rutas de chat, modelos e imágenes no tienen la protección contra navegadores que sí
  tienen las de cuentas.
- Vincular desde otra máquina no es automático, porque la vuelta de Google va a
  `localhost:51121` en la máquina del navegador: hay que pegar esa dirección en la página
  `/vincular` o usar `--login-sin-navegador`.
- `usage` es una estimación cuando Google no manda el suyo.

---

## Lo que hace por su cuenta

Peticiones a Google que nadie le pide y que consumen cuota:

| Cuándo | Qué hace |
|---|---|
| Al vincular una cuenta | Una generación mínima, para saber si la cuenta genera |
| Cada 10 minutos, por cada par (cuenta, modelo) apuntado sin capacidad | Una prueba de ese modelo. Mira cada 60 s si hay algo que probar; sin pares apuntados no va a Google |
| Cada hora, por cada cuenta por verificar | Una prueba para ver si ya genera |
| `POST /v1/auth/cuota` con `leer=todas&forzar=1` | Una generación mínima con cada cuenta de reserva |

---

## Con quién habla

- **Google, API interna de Antigravity.** No es una API pública ni documentada: puede cambiar
  o cortarse sin aviso. Usa las operaciones `streamGenerateContent`, `loadCodeAssist` y
  `fetchAvailableModels` en `daily-cloudcode-pa.googleapis.com` y
  `daily-cloudcode-pa.sandbox.googleapis.com`; las cuentas con condiciones de Google Cloud van
  a `cloudcode-pa.googleapis.com`. El proyecto por defecto es `aicode-consumers`.
- **Cómo se presenta.** Con el `User-Agent` de la línea de órdenes de Antigravity
  (`antigravity/cli/1.4.12 (…)`) y como tipo de cliente `ANTIGRAVITY`. Usar cuentas así puede
  ir contra las condiciones de uso de Google, y Google puede deshabilitarlas.
- **Google, inicio de sesión.** `accounts.google.com` para pedir el permiso,
  `oauth2.googleapis.com` para canjearlo y renovarlo y, si hace falta para saber el correo de
  la cuenta, `www.googleapis.com`.
- **Pollinations** (`image.pollinations.ai`), un tercero, solo desde la ruta de imágenes y
  solo si Google no da la imagen.

El código no tiene telemetría ni ningún otro destino de red.

---

## Estructura de la carpeta

| Ruta | Qué es |
|---|---|
| `proxy.py` | El lanzador: el servidor y la orden `cuentas` |
| `modulos/antigravity_bridge/client.py` | El cliente de Google, el relevo y las imágenes |
| `modulos/antigravity_bridge/oauth_auth.py` | OAuth, las cuentas y su línea de órdenes |
| `modulos/antigravity_bridge/proxy_server.py` | Las rutas HTTP |
| `core/paths.py` | La raíz, el `.env`, la carpeta `datos/` y la escritura atómica |
| `core/models.py` | El catálogo de modelos |
| `ejemplos/` | `cliente_openai.py`, `streaming.py` y `curl.sh` |
| `datos/` | Estado en tiempo de ejecución. Se crea sola y git la ignora |

`modulos/antigravity_bridge/` es una copia exacta del módulo de Atlas y aquí no se edita: para
actualizarla se copian sus cuatro ficheros. `core/` tiene solo lo que ese módulo necesita.
