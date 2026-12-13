"""Límite de intentos de contraseña por dirección IP (se olvida a los 15 minutos)."""
from flask import request

from src.core.redis_client import redis

MAX_INTENTOS = 8


def _ip():
    return request.headers.get("x-forwarded-for", "").split(",")[0].strip() or request.remote_addr or "?"


def _clave_intentos():
    return f"etiquetas:intentos:{_ip()}"


def bloqueado():
    try:
        return int(redis("GET", _clave_intentos()) or 0) >= MAX_INTENTOS
    except Exception:
        return False


def registrar_fallo():
    try:
        n = redis("INCR", _clave_intentos())
        if n == 1:
            redis("EXPIRE", _clave_intentos(), 900)
    except Exception:
        pass


def limpiar_fallos():
    try:
        redis("DEL", _clave_intentos())
    except Exception:
        pass
