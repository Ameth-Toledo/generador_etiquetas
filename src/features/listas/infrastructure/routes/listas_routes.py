from flask import Blueprint

from src.features.listas.infrastructure.controllers.listas_controller import api_borrar, api_guardar, api_listar

listas_bp = Blueprint("listas", __name__)
listas_bp.add_url_rule("/api/listas", view_func=api_listar, methods=["GET"])
listas_bp.add_url_rule("/api/listas/<id_>", view_func=api_guardar, methods=["PUT"])
listas_bp.add_url_rule("/api/listas/<id_>", view_func=api_borrar, methods=["DELETE"])
