"""API de listas: GET /api/listas, PUT y DELETE /api/listas/<id>."""
import re

from flask import jsonify, request

from src.features.listas.infrastructure.dependencies import borrar_lista, guardar_lista, listar_listas

ID_VALIDO = r"[A-Za-z0-9_-]{1,40}"


def api_listar():
    try:
        listas = listar_listas.execute()
    except Exception:
        return jsonify(error="La nube no está disponible."), 503
    return jsonify(listas)


def api_guardar(id_):
    if not re.fullmatch(ID_VALIDO, id_):
        return jsonify(error="Id no válido."), 400
    try:
        guardar_lista.execute(id_, request.get_json(silent=True))
    except (ValueError, TypeError):
        return jsonify(error="Lista no válida."), 400
    except Exception:
        return jsonify(error="No se pudo guardar."), 503
    return jsonify(ok=True)


def api_borrar(id_):
    if not re.fullmatch(ID_VALIDO, id_):
        return jsonify(error="Id no válido."), 400
    try:
        borrar_lista.execute(id_)
    except Exception:
        return jsonify(error="No se pudo borrar."), 503
    return jsonify(ok=True)
