import json

from src.features.chat.domain.acciones import validar_acciones
from src.features.documentos.domain.documento import validar_documento

MAX_MENSAJES = 12
MAX_CARACTERES = 4000
MAX_TOTAL = 40000


def preparar_historial(mensajes):
    if not isinstance(mensajes, list) or not mensajes:
        raise ValueError("Escribe un mensaje.")
    limpios = []
    for m in mensajes[-MAX_MENSAJES:]:
        if not isinstance(m, dict):
            raise ValueError("Mensaje no válido.")
        rol = m.get("role")
        texto = str(m.get("content") or "").strip()[:MAX_CARACTERES]
        if rol == "user":
            limpios.append({"role": "user", "content": texto})
        elif rol == "assistant":
            try:
                documento = validar_documento(m["documento"]) if m.get("documento") else None
            except ValueError:
                documento = None
            acciones = validar_acciones(m.get("acciones"))[0]
            limpios.append({"role": "assistant",
                            "content": json.dumps({"respuesta": texto, "documento": documento, "acciones": acciones},
                                                  ensure_ascii=False)})
        else:
            raise ValueError("Mensaje no válido.")
    if limpios[0]["role"] != "user":
        limpios = limpios[1:]
    if not limpios or limpios[-1]["role"] != "user" or not limpios[-1]["content"]:
        raise ValueError("Escribe un mensaje.")
    if sum(len(m["content"]) for m in limpios) > MAX_TOTAL:
        raise ValueError("La conversación ya es muy larga. Empieza una nueva.")
    return limpios
