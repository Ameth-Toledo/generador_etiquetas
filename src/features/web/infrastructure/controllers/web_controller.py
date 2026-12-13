"""La página, la app instalable (PWA) y el ping diario."""
import json
import os
import time

from flask import Response, send_file

from src.core.redis_client import redis
from src.features.web.infrastructure.adapters.iconos import LOGO, _icono
from src.features.web.infrastructure.pages.service_worker import SERVICE_WORKER

PAGINAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pages")


def _leer(nombre):
    with open(os.path.join(PAGINAS, nombre), encoding="utf-8") as f:
        return f.read()


HTML = _leer("index.html")
ESTILOS = _leer("styles.css")
SCRIPT_APP = _leer("main.js")
SCRIPT_TEMA = _leer("script.js")


def inicio():
    return HTML


def _archivo(texto, tipo):
    return Response(texto, mimetype=tipo, headers={"Cache-Control": "no-cache"})


def estilos():
    return _archivo(ESTILOS, "text/css")


def script_app():
    return _archivo(SCRIPT_APP, "text/javascript")


def script_tema():
    return _archivo(SCRIPT_TEMA, "text/javascript")


def ping():
    """Lo llama el Cron de Vercel cada día para que Upstash no archive la base."""
    try:
        redis("SET", "etiquetas:ultimo_ping", str(int(time.time())))
    except Exception:
        return "sin nube", 200
    return "ok", 200


def icono(tam):
    if tam not in (192, 512):
        return "", 404
    return Response(_icono(tam), mimetype="image/png", headers={"Cache-Control": "public, max-age=86400"})


def manifiesto():
    datos = {
        "id": "/",
        "name": "Generador de etiquetas",
        "short_name": "Etiquetas",
        "description": "Genera etiquetas de precio en PDF.",
        "lang": "es",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#f4f5f7",
        "theme_color": "#f4f5f7",
        "icons": [
            {"src": "/icono-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/icono-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        ],
    }
    return Response(json.dumps(datos), mimetype="application/manifest+json")


def service_worker():
    return Response(SERVICE_WORKER, mimetype="application/javascript",
                    headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"})


def logo():
    """Icono de la pestaña (src/core/assets/logo-etiquetas.png)."""
    if not os.path.exists(LOGO):
        return "", 404
    return send_file(LOGO, mimetype="image/png", max_age=86400)
