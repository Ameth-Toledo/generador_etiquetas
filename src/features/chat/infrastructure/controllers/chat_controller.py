import base64

from flask import jsonify, request

from src.core.config import GROQ_API_KEY
from src.core.rate_limit import limite_excedido
from src.features.chat.domain.errores import ChatNoConfigurado, ErrorModelo
from src.features.chat.infrastructure.dependencies import conversar

PETICIONES = 20
VENTANA = 600


def api_chat():
    if not GROQ_API_KEY:
        return jsonify(error="El chat no está configurado: falta la variable GROQ_API_KEY."), 503
    datos = request.get_json(silent=True)
    mensajes = datos.get("mensajes") if isinstance(datos, dict) else None
    if limite_excedido("chat", PETICIONES, VENTANA):
        return jsonify(error="Demasiadas preguntas seguidas. Espera unos minutos."), 429
    try:
        resultado = conversar.execute(mensajes)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except ChatNoConfigurado:
        return jsonify(error="El chat no está configurado: falta la variable GROQ_API_KEY."), 503
    except ErrorModelo as e:
        return jsonify(error=e.mensaje), e.estado
    archivo = resultado["archivo"]
    return jsonify(
        respuesta=resultado["respuesta"],
        documento=archivo["documento"] if archivo else None,
        acciones=resultado["acciones"],
        archivo={"nombre": archivo["nombre"], "mimetype": archivo["mimetype"],
                 "datos": base64.b64encode(archivo["contenido"]).decode()} if archivo else None,
    )
