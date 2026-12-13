from flask import Blueprint

from src.features.chat.infrastructure.controllers.chat_controller import api_chat

chat_bp = Blueprint("chat", __name__)
chat_bp.add_url_rule("/api/chat", view_func=api_chat, methods=["POST"])
