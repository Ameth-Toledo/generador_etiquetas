"""Usuarios y contraseñas. Las contraseñas se guardan como hash, nunca en texto."""
import hashlib
import hmac
import json
import os

from src.core.config import PASSWORD

def hacer_clave(clave, sal=None):
    sal = sal or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, 200_000)
    return f"v1.{sal.hex()}.{h.hex()}"


def clave_ok(clave, guardada):
    try:
        _, sal, h = guardada.split(".")
        calc = hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), 200_000)
        return hmac.compare_digest(calc.hex(), h)
    except Exception:
        return False


def _cargar_usuarios():
    crudo = os.environ.get("USUARIOS", "").strip()
    if not crudo:
        return []
    try:
        return [{"usuario": str(u["usuario"]), "correo": str(u.get("correo", "")),
                 "clave": str(u["clave"])} for u in json.loads(crudo)]
    except Exception:
        print("USUARIOS no es un JSON válido: nadie podrá entrar hasta corregirlo.")
        return []


USUARIOS = _cargar_usuarios()
AUTH = bool(os.environ.get("USUARIOS", "").strip() or PASSWORD)
CLAVE_FALSA = hacer_clave("sin-usuario")


def verificar_clave_actual(clave, usuario):
    """Confirma la contraseña de quien tiene la sesión abierta. Sin login no hay contraseña que pedir."""
    if not AUTH:
        return True
    if USUARIOS:
        u = next((x for x in USUARIOS if x["usuario"] == usuario), None)
        return bool(u) and clave_ok(clave, u["clave"])
    return bool(PASSWORD) and hmac.compare_digest(clave.encode(), PASSWORD.encode())
