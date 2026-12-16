import hashlib
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(RAIZ, "src", "core", "assets")
ICONOS = os.path.join(RAIZ, "src", "core", "icons")
PLANTILLA = os.path.join(ASSETS, "PRECIOS_ALEXIS.pdf")
SALIDA = os.path.join(RAIZ, "etiquetas.pdf")


def _var(*nombres):
    for n in nombres:
        if os.environ.get(n):
            return os.environ[n]
    return None


REDIS_URL = _var("UPSTASH_REDIS_REST_URL", "KV_REST_API_URL", "STORAGE_REST_API_URL")
REDIS_TOKEN = _var("UPSTASH_REDIS_REST_TOKEN", "KV_REST_API_TOKEN", "STORAGE_REST_API_TOKEN")
PASSWORD = os.environ.get("APP_PASSWORD", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL") or "llama-3.3-70b-versatile"

SECRET_KEY = os.environ.get("SECRET_KEY") or hashlib.sha256(
    ("etiquetas|" + PASSWORD + "|" + os.environ.get("USUARIOS", "") + "|" + (REDIS_TOKEN or "")).encode()).hexdigest()
