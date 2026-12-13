from flask import Blueprint

from src.features.etiquetas.infrastructure.controllers.generar_controller import generar

etiquetas_bp = Blueprint("etiquetas", __name__)
etiquetas_bp.add_url_rule("/generar", view_func=generar, methods=["POST"])
