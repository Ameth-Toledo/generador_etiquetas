from flask import Blueprint

from src.features.documentos.infrastructure.controllers.documentos_controller import (
    api_archivo, api_borrar, api_guardar, api_leer, api_listar)

documentos_bp = Blueprint("documentos", __name__)
documentos_bp.add_url_rule("/api/documentos", view_func=api_listar, methods=["GET"])
documentos_bp.add_url_rule("/api/documentos/archivo", view_func=api_archivo, methods=["POST"])
documentos_bp.add_url_rule("/api/documentos/<id_>", view_func=api_leer, methods=["GET"])
documentos_bp.add_url_rule("/api/documentos/<id_>", view_func=api_guardar, methods=["PUT"])
documentos_bp.add_url_rule("/api/documentos/<id_>", view_func=api_borrar, methods=["DELETE"])
