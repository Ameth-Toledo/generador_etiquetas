"""API del catálogo: todos los productos guardados, aparte de las listas.

Quitar un producto de una lista o vaciarla NO lo borra de aquí; borrarlo de verdad pide la
contraseña de quien tiene la sesión.
"""
import re

from flask import jsonify, request, session

from src.core.rate_limit import bloqueado, limpiar_fallos, registrar_fallo
from src.core.security import AUTH, verificar_clave_actual
from src.features.catalogo.infrastructure.dependencies import eliminar_catalogo, guardar_catalogo, leer_catalogo

MAX_LOTE_CATALOGO = 2000


def api_catalogo_leer():
    """Devuelve el catálogo por páginas (cursor), cada una de ~1 MB como máximo."""
    cursor = request.args.get("cursor", "0")
    if not re.fullmatch(r"\d{1,20}", cursor):
        return jsonify(error="Cursor no válido."), 400
    try:
        filas, cursor, total = leer_catalogo.execute(cursor)
    except Exception:
        return jsonify(error="La nube no está disponible."), 503
    return jsonify(productos=filas, cursor=cursor, total=total)


def api_catalogo_guardar():
    """Agrega o actualiza productos (por su clave) en un solo comando Redis."""
    datos = request.get_json(silent=True)
    lote = datos.get("productos") if isinstance(datos, dict) else None
    if not isinstance(lote, list) or not lote or len(lote) > MAX_LOTE_CATALOGO:
        return jsonify(error=f"Manda de 1 a {MAX_LOTE_CATALOGO} productos."), 400
    try:
        claves = guardar_catalogo.execute(lote)
    except ValueError:
        return jsonify(error="Hay un producto no válido (revisa nombre y precio)."), 400
    except Exception:
        return jsonify(error="No se pudo guardar en el catálogo."), 503
    return jsonify(claves=claves)


def api_catalogo_eliminar():
    """Borra productos del catálogo. Pide la contraseña de quien tiene la sesión abierta."""
    datos = request.get_json(silent=True)
    datos = datos if isinstance(datos, dict) else {}
    claves = datos.get("claves")
    if not (isinstance(claves, list) and 1 <= len(claves) <= 50
            and all(isinstance(k, str) and 0 < len(k) <= 80 for k in claves)):
        return jsonify(error="Claves no válidas."), 400
    if AUTH:
        if bloqueado():
            return jsonify(error="Demasiados intentos. Espera 15 minutos."), 429
        if not verificar_clave_actual(str(datos.get("clave", "")), session.get("usuario")):
            registrar_fallo()
            return jsonify(error="Contraseña incorrecta."), 403
        limpiar_fallos()
    try:
        eliminados = eliminar_catalogo.execute(claves)
    except Exception:
        return jsonify(error="No se pudo borrar del catálogo."), 503
    return jsonify(eliminados=eliminados)
