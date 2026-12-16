"""Rutas del proxy: raíz, `.env`, carpeta `datos/` y escritura atómica de ficheros."""
import os
import sys

_CARPETA_DE_DATOS = "datos"


def is_frozen() -> bool:
    """True si el proceso es un ejecutable congelado (PyInstaller o similar)."""
    return bool(getattr(sys, "frozen", False))


def app_root() -> str:
    """Carpeta base: la del ejecutable, o la raíz del repositorio si corre como script."""
    if is_frozen():
        return os.path.dirname(os.path.abspath(sys.executable))
    # Este archivo vive en core/; la raíz es un nivel arriba.
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def datos_dir() -> str:
    """Carpeta de estado en tiempo de ejecución (`datos/`), creada si no existe."""
    ruta = os.path.join(app_root(), _CARPETA_DE_DATOS)
    os.makedirs(ruta, exist_ok=True)
    return ruta


def dato(nombre: str) -> str:
    """Ruta de un archivo o carpeta de estado dentro de `datos/`."""
    return os.path.join(datos_dir(), nombre)


def escribir_entero(ruta: str, texto: str, reintentos: int = 1, newline: str = None) -> None:
    """Escribe el fichero entero (temporal y `os.replace`) o no lo toca; si falla, levanta la
    excepción.

    `reintentos` repite tras una pausa: en Windows un antivirus puede bloquear el fichero un
    instante. `newline=""` escribe los finales de línea tal cual vienen en `texto`.
    """
    import tempfile
    import time
    carpeta = os.path.dirname(os.path.abspath(ruta))
    os.makedirs(carpeta, exist_ok=True)
    fd, temporal = tempfile.mkstemp(dir=carpeta, prefix="." + os.path.basename(ruta) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline=newline) as f:
            f.write(texto)
            f.flush()
            os.fsync(f.fileno())
        for intento in range(max(0, reintentos) + 1):
            try:
                os.replace(temporal, ruta)
                return
            except PermissionError:
                if intento >= reintentos:
                    raise
                time.sleep(0.05)
    except BaseException:
        try:
            os.remove(temporal)
        except OSError:
            pass
        raise


def env_path() -> str:
    """Ruta del `.env` junto a app_root(). Sin ruta, load_dotenv() sube desde el cwd y puede
    cargar un `.env` ajeno.
    """
    return os.path.join(app_root(), ".env")
