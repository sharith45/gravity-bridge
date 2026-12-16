"""Lanzador de Gravity Bridge: arranca el servidor compatible con OpenAI o gestiona las cuentas de Google."""
import argparse
import os
import sys

# Lanzado desde otra carpeta, `core` y `modulos` deben salir de aquí y no de otro proyecto.
_RAIZ = os.path.dirname(os.path.abspath(__file__))
if sys.path[:1] != [_RAIZ]:
    sys.path.insert(0, _RAIZ)

PUERTO_POR_DEFECTO = 8088


# El módulo es copia exacta del de Atlas: el nombre del banner se cambia aquí, no allí.
_ARTE = ("█▀▀ █▀█ ▄▀█ █ █ █ ▀█▀ █▄█   █▄▄ █▀█ █ █▀▄ █▀▀ █▀▀",
         "█▄█ █▀▄ █▀█ ▀▄▀ █  █   █    █▄█ █▀▄ █ █▄▀ █▄█ ██▄")


def _servir(puerto: int) -> None:
    from modulos.antigravity_bridge import proxy_server
    proxy_server._ARTE = _ARTE
    proxy_server.iniciar_servidor_proxy(puerto)


def _cuentas(argumentos: list) -> None:
    # La gestión de cuentas es la línea de órdenes de `oauth_auth`: se le pasan sus opciones tal cual.
    from modulos.antigravity_bridge import oauth_auth
    sys.argv = ["proxy.py cuentas"] + argumentos
    oauth_auth.main()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="proxy.py",
        description="Gravity Bridge: proxy local compatible con la API de OpenAI que usa Antigravity de Google.",
    )
    ordenes = parser.add_subparsers(dest="orden")
    servir = ordenes.add_parser("servir", help="Arranca el servidor en 127.0.0.1 (lo que hace sin orden).")
    servir.add_argument("--puerto", type=int, default=PUERTO_POR_DEFECTO,
                        help=f"Puerto de escucha (por defecto {PUERTO_POR_DEFECTO}).")
    ordenes.add_parser(
        "cuentas", add_help=False,
        help="Gestiona las cuentas: --list, --login (vincular), --login-sin-navegador, --switch <correo>, --rotate. "
             "Sin opción, lista.",
    )
    parser.add_argument("--puerto", type=int, default=PUERTO_POR_DEFECTO,
                        help=f"Puerto del servidor cuando se arranca sin orden (por defecto {PUERTO_POR_DEFECTO}).")

    args, resto = parser.parse_known_args()
    if args.orden == "cuentas":
        _cuentas(resto)
        return
    if resto:
        parser.error(f"opciones no reconocidas: {' '.join(resto)}")
    _servir(args.puerto)


if __name__ == "__main__":
    main()
