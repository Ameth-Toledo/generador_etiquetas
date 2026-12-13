from flask import Blueprint

from src.features.auth.infrastructure.controllers.auth_controller import api_yo, login, proteger, salir

auth_bp = Blueprint("auth", __name__)
auth_bp.before_app_request(proteger)
auth_bp.add_url_rule("/login", view_func=login, methods=["GET", "POST"])
auth_bp.add_url_rule("/salir", view_func=salir, methods=["GET"])
auth_bp.add_url_rule("/api/yo", view_func=api_yo, methods=["GET"])
