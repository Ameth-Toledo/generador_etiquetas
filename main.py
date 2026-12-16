import os
from datetime import timedelta

from flask import Flask

from src.core.config import SECRET_KEY
from src.features.auth.infrastructure.routes.auth_routes import auth_bp
from src.features.catalogo.infrastructure.routes.catalogo_routes import catalogo_bp
from src.features.chat.infrastructure.routes.chat_routes import chat_bp
from src.features.documentos.infrastructure.routes.documentos_routes import documentos_bp
from src.features.etiquetas.infrastructure.routes.etiquetas_routes import etiquetas_bp
from src.features.listas.infrastructure.routes.listas_routes import listas_bp
from src.features.web.infrastructure.routes.web_routes import web_bp

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.permanent_session_lifetime = timedelta(days=30)
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.environ.get("VERCEL")))

for blueprint in (auth_bp, listas_bp, catalogo_bp, etiquetas_bp, chat_bp, documentos_bp, web_bp):
    app.register_blueprint(blueprint)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
