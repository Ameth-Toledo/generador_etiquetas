import json

from src.features.documentos.domain.documento import validar_documento

MAX_DOCUMENTOS = 300
MAX_BYTES = 400000


def resumen(registro):
    return {k: registro.get(k) for k in ("id", "titulo", "formato", "creado", "actualizado")}


def armar_registro(id_, datos, existente, ahora):
    documento = validar_documento(datos.get("documento") if isinstance(datos, dict) else None)
    if len(json.dumps(documento, ensure_ascii=False)) > MAX_BYTES:
        raise ValueError("El documento es demasiado grande para guardarlo.")
    return {
        "id": id_,
        "titulo": documento["titulo"],
        "formato": documento["formato"],
        "creado": int(existente.get("creado") or ahora) if existente else ahora,
        "actualizado": ahora,
        "documento": documento,
    }
