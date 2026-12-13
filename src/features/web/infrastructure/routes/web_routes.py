from flask import Blueprint

from src.features.web.infrastructure.controllers.web_controller import (
    icono, inicio, logo, manifiesto, ping, service_worker)

web_bp = Blueprint("web", __name__)
web_bp.add_url_rule("/", view_func=inicio, methods=["GET"])
web_bp.add_url_rule("/ping", view_func=ping, methods=["GET"])
web_bp.add_url_rule("/icono-<int:tam>.png", view_func=icono, methods=["GET"])
web_bp.add_url_rule("/manifest.webmanifest", view_func=manifiesto, methods=["GET"])
web_bp.add_url_rule("/sw.js", view_func=service_worker, methods=["GET"])
web_bp.add_url_rule("/logo-etiquetas.png", view_func=logo, methods=["GET"])
