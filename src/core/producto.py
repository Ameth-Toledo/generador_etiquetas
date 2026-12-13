"""Reglas del producto que comparten las listas, el catálogo y los PDF."""

CAMPOS = ("nombre", "detalle", "codigo", "medida", "precio")


def separar_precio(valor):
    num = float(str(valor).replace("$", "").replace(",", "").strip())
    entero, cent = f"{num:.2f}".split(".")
    return f"{int(entero):,}", cent


def texto_de(p, clave):
    return " ".join(str(p.get(clave, "")).split())


def precio_texto(p):
    entero, cent = separar_precio(p["precio"])
    return "$" + entero, "." + cent
