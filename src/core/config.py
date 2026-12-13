"""Configuración compartida: rutas de los archivos y variables de entorno."""
import hashlib
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(RAIZ, "src", "core", "assets")
PLANTILLA = os.path.join(ASSETS, "PRECIOS_ALEXIS.pdf")
SALIDA = os.path.join(RAIZ, "etiquetas.pdf")


def _var(*nombres):
    """Primera variable de entorno que exista (según el prefijo que elija Vercel)."""
    for n in nombres:
        if os.environ.get(n):
            return os.environ[n]
    return None


REDIS_URL = _var("UPSTASH_REDIS_REST_URL", "KV_REST_API_URL", "STORAGE_REST_API_URL")
REDIS_TOKEN = _var("UPSTASH_REDIS_REST_TOKEN", "KV_REST_API_TOKEN", "STORAGE_REST_API_TOKEN")
PASSWORD = os.environ.get("APP_PASSWORD", "")

SECRET_KEY = os.environ.get("SECRET_KEY") or hashlib.sha256(
    ("etiquetas|" + PASSWORD + "|" + os.environ.get("USUARIOS", "") + "|" + (REDIS_TOKEN or "")).encode()).hexdigest()
