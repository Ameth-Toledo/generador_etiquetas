from flask import Blueprint

from src.features.catalogo.infrastructure.controllers.catalogo_controller import (
    api_catalogo_eliminar, api_catalogo_guardar, api_catalogo_leer)

catalogo_bp = Blueprint("catalogo", __name__)
catalogo_bp.add_url_rule("/api/catalogo", view_func=api_catalogo_leer, methods=["GET"])
catalogo_bp.add_url_rule("/api/catalogo", view_func=api_catalogo_guardar, methods=["POST"])
catalogo_bp.add_url_rule("/api/catalogo/eliminar", view_func=api_catalogo_eliminar, methods=["POST"])
