"""
Página web para generar etiquetas, con listas guardadas en Upstash Redis.

Local:     pip install flask pymupdf fonttools   y   python main.py   -> http://localhost:5000
           (sin variables de entorno funciona en "modo local": listas en el navegador)

Variables de entorno en Vercel:
  UPSTASH_REDIS_REST_URL / _TOKEN  (o KV_REST_API_URL / _TOKEN, o STORAGE_REST_API_URL / _TOKEN)
      -> las agrega solas la integración de Upstash.
  USUARIOS       (opcional) usuarios con login, en JSON (ver crear_usuarios.py).
  APP_PASSWORD   (opcional) una sola contraseña compartida, si no usas USUARIOS.
  SECRET_KEY     (opcional) texto largo al azar para firmar la sesión.

Estructura:
  src/core/      lo compartido: configuración, Redis, seguridad, fuentes y texto de los PDF, archivos (assets)
  src/features/  una carpeta por función (auth, listas, catalogo, etiquetas, web), cada una con
                 application (casos de uso), domain (reglas) e infrastructure (controllers, routes, adapters)
"""
import os
from datetime import timedelta

from flask import Flask

from src.core.config import SECRET_KEY
from src.features.auth.infrastructure.routes.auth_routes import auth_bp
from src.features.catalogo.infrastructure.routes.catalogo_routes import catalogo_bp
from src.features.etiquetas.infrastructure.routes.etiquetas_routes import etiquetas_bp
from src.features.listas.infrastructure.routes.listas_routes import listas_bp
from src.features.web.infrastructure.routes.web_routes import web_bp

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.permanent_session_lifetime = timedelta(days=30)
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.environ.get("VERCEL")))

for blueprint in (auth_bp, listas_bp, catalogo_bp, etiquetas_bp, web_bp):
    app.register_blueprint(blueprint)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
