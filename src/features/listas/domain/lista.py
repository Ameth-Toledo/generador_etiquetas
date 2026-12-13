"""Reglas de una lista de productos."""
from src.core.producto import CAMPOS


def limpiar_lista(d, id_):
    if not isinstance(d, dict) or not isinstance(d.get("productos"), list) or len(d["productos"]) > 1000:
        raise ValueError("lista no válida")
    return {
        "id": id_,
        "fecha": str(d.get("fecha", ""))[:20],
        "nombre": str(d.get("nombre", ""))[:80],
        "creada": int(d.get("creada") or 0),
        "productos": [{**{k: str(p.get(k, ""))[:120] for k in CAMPOS},
                       **({"editado": True} if p.get("editado") else {})} for p in d["productos"]],
    }
