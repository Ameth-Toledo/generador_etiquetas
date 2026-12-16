import base64
import re

from flask import jsonify, request

from src.core.rate_limit import limite_excedido
from src.features.documentos.domain.documento import validar_documento
from src.features.documentos.infrastructure.dependencies import (
    borrar_documento, generar_documento, guardar_documento, leer_documento, listar_documentos)

ID_VALIDO = r"[A-Za-z0-9_-]{1,40}"
ARCHIVOS = 40
VENTANA = 600


def api_listar():
    try:
        return jsonify(listar_documentos.execute())
    except Exception:
        return jsonify(error="La nube no está disponible."), 503


def api_leer(id_):
    if not re.fullmatch(ID_VALIDO, id_):
        return jsonify(error="Id no válido."), 400
    try:
        registro = leer_documento.execute(id_)
    except Exception:
        return jsonify(error="La nube no está disponible."), 503
    if not registro:
        return jsonify(error="No encontré ese documento."), 404
    return jsonify(registro)


def api_guardar(id_):
    if not re.fullmatch(ID_VALIDO, id_):
        return jsonify(error="Id no válido."), 400
    try:
        return jsonify(guardar_documento.execute(id_, request.get_json(silent=True)))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception:
        return jsonify(error="No se pudo guardar el documento."), 503


def api_borrar(id_):
    if not re.fullmatch(ID_VALIDO, id_):
        return jsonify(error="Id no válido."), 400
    try:
        borrar_documento.execute(id_)
    except Exception:
        return jsonify(error="No se pudo borrar el documento."), 503
    return jsonify(ok=True)


def api_archivo():
    datos = request.get_json(silent=True)
    datos = datos if isinstance(datos, dict) else {}
    if limite_excedido("archivo", ARCHIVOS, VENTANA):
        return jsonify(error="Demasiadas descargas seguidas. Espera unos minutos."), 429
    try:
        documento = validar_documento(datos.get("documento"))
        resultado = generar_documento.execute({**documento, "formato": datos.get("formato") or documento["formato"]})
    except ValueError:
        return jsonify(error="Documento no válido."), 400
    except Exception:
        return jsonify(error="No se pudo armar el archivo."), 500
    return jsonify(archivo={"nombre": resultado["nombre"], "mimetype": resultado["mimetype"],
                            "datos": base64.b64encode(resultado["contenido"]).decode()})
