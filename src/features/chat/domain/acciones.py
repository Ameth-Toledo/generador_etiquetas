from src.core.producto import CAMPOS, separar_precio

MAX_ACCIONES = 10


def _texto(valor, largo):
    return " ".join(str(valor if valor is not None else "").split())[:largo]


def _precio(valor):
    try:
        entero, cent = separar_precio(valor)
    except ValueError:
        return None
    if entero.startswith("-"):
        return None
    return f"{entero.replace(',', '')}.{cent}"


def _accion(a):
    if not isinstance(a, dict) or a.get("tipo") != "editar_producto":
        return None
    crudos = a.get("cambios")
    if not isinstance(crudos, dict):
        return None
    cambios = {k: _texto(crudos[k], 120) for k in CAMPOS if k in crudos}
    if not cambios or ("nombre" in cambios and not cambios["nombre"]):
        return None
    if "precio" in cambios:
        cambios["precio"] = _precio(cambios["precio"])
        if cambios["precio"] is None:
            return None
    codigo = _texto(a.get("codigo"), 60)
    buscar = "" if codigo else _texto(a.get("buscar"), 120)
    if not codigo and not buscar:
        return None
    return {"tipo": "editar_producto", "codigo": codigo, "buscar": buscar, "cambios": cambios}


def validar_acciones(lista):
    if not isinstance(lista, list):
        return [], 0
    validas = [x for x in (_accion(a) for a in lista[:MAX_ACCIONES]) if x]
    return validas, len(lista) - len(validas)
