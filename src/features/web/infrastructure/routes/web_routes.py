from flask import Blueprint

from src.features.web.infrastructure.controllers.web_controller import (
    estilos, icono, icono_documento, inicio, logo, manifiesto, ping, script_app, script_asistente, script_tema,
    service_worker)

web_bp = Blueprint("web", __name__)
web_bp.add_url_rule("/", view_func=inicio, methods=["GET"])
web_bp.add_url_rule("/asistente", view_func=inicio, methods=["GET"])
web_bp.add_url_rule("/asistente.js", view_func=script_asistente, methods=["GET"])
web_bp.add_url_rule("/styles.css", view_func=estilos, methods=["GET"])
web_bp.add_url_rule("/main.js", view_func=script_app, methods=["GET"])
web_bp.add_url_rule("/script.js", view_func=script_tema, methods=["GET"])
web_bp.add_url_rule("/icons/<nombre>.svg", view_func=icono_documento, methods=["GET"])
web_bp.add_url_rule("/ping", view_func=ping, methods=["GET"])
web_bp.add_url_rule("/icono-<int:tam>.png", view_func=icono, methods=["GET"])
web_bp.add_url_rule("/manifest.webmanifest", view_func=manifiesto, methods=["GET"])
web_bp.add_url_rule("/sw.js", view_func=service_worker, methods=["GET"])
web_bp.add_url_rule("/logo-etiquetas.png", view_func=logo, methods=["GET"])
