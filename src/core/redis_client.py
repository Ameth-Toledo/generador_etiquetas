"""Cliente de Upstash Redis por su API REST."""
import json
import urllib.request

from src.core.config import REDIS_TOKEN, REDIS_URL


def redis(*comando):
    """Ejecuta un comando en Upstash por su API REST."""
    if not (REDIS_URL and REDIS_TOKEN):
        raise RuntimeError("nube no configurada")
    req = urllib.request.Request(
        REDIS_URL, data=json.dumps(list(comando)).encode(), method="POST",
        headers={"Authorization": f"Bearer {REDIS_TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as r:
        datos = json.loads(r.read())
    if "error" in datos:
        raise RuntimeError(datos["error"])
    return datos["result"]
