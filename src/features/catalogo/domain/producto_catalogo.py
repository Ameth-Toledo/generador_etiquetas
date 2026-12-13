"""Reglas de los productos del catálogo."""
import hashlib

from src.core.producto import CAMPOS, separar_precio

def _norm(texto):
    return " ".join(str(texto or "").split()).upper()


def clave_producto(p):
    """El código normalizado; si el producto no trae código, una huella de nombre+detalle+medida."""
    codigo = _norm(p.get("codigo"))
    if codigo:
        return codigo[:60]
    huella = hashlib.sha1("|".join(_norm(p.get(k)) for k in ("nombre", "detalle", "medida")).encode()).hexdigest()
    return "N:" + huella[:12]


def limpiar_producto(p):
    if not isinstance(p, dict):
        raise ValueError("producto no válido")
    prod = {k: " ".join(str(p.get(k, "")).split())[:120] for k in CAMPOS}
    separar_precio(prod["precio"])
    if not prod["nombre"]:
        raise ValueError("falta el nombre")
    return prod
