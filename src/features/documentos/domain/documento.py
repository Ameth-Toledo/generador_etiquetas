import re

FUENTE = "Poppins"
FORMATOS = ("pdf", "xlsx", "docx", "pptx")
ALIAS = {"excel": "xlsx", "xls": "xlsx", "word": "docx", "doc": "docx", "powerpoint": "pptx", "ppt": "pptx"}
MIMETYPES = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}
TIPOS = {"subtitulo": "subtitulo", "titulo": "subtitulo", "texto": "texto", "parrafo": "texto",
         "lista": "lista", "tabla": "tabla"}
MAX_SECCIONES = 80
MAX_ITEMS = 100
MAX_COLUMNAS = 12
MAX_FILAS = 500


def _linea(valor, maximo):
    return " ".join(str("" if valor is None else valor).split())[:maximo]


def _bloque(valor, maximo):
    return str("" if valor is None else valor).replace("\r", "").strip()[:maximo]


def _tabla(s):
    columnas = [_linea(c, 80) for c in (s.get("columnas") or []) if isinstance(s.get("columnas"), list)][:MAX_COLUMNAS]
    filas = s.get("filas")
    if not columnas or not isinstance(filas, list):
        return None
    limpias = []
    for fila in filas[:MAX_FILAS]:
        if not isinstance(fila, list):
            continue
        celdas = [_linea(c, 200) for c in fila[:len(columnas)]]
        limpias.append(celdas + [""] * (len(columnas) - len(celdas)))
    return {"tipo": "tabla", "columnas": columnas, "filas": limpias}


def _seccion(s):
    if not isinstance(s, dict):
        return None
    tipo = TIPOS.get(_linea(s.get("tipo"), 20).lower())
    if tipo == "subtitulo":
        texto = _linea(s.get("texto"), 150)
        return {"tipo": tipo, "texto": texto} if texto else None
    if tipo == "texto":
        texto = _bloque(s.get("texto"), 4000)
        return {"tipo": tipo, "texto": texto} if texto else None
    if tipo == "lista":
        items = [_linea(i, 300) for i in (s.get("items") or []) if isinstance(s.get("items"), list)][:MAX_ITEMS]
        items = [i for i in items if i]
        return {"tipo": tipo, "items": items} if items else None
    if tipo == "tabla":
        return _tabla(s)
    return None


def validar_documento(datos):
    if not isinstance(datos, dict):
        raise ValueError("documento no válido")
    formato = _linea(datos.get("formato"), 20).lower().lstrip(".")
    formato = ALIAS.get(formato, formato)
    if formato not in FORMATOS:
        formato = "pdf"
    secciones = datos.get("secciones")
    if not isinstance(secciones, list):
        raise ValueError("documento sin secciones")
    limpias = [x for x in (_seccion(s) for s in secciones[:MAX_SECCIONES]) if x]
    if not limpias:
        raise ValueError("documento sin contenido")
    return {"formato": formato, "titulo": _linea(datos.get("titulo"), 120) or "Documento", "secciones": limpias}


def nombre_archivo(titulo, formato):
    base = re.sub(r"[^\w\- ]+", "_", titulo).strip(" _")[:60].strip() or "documento"
    return f"{base}.{formato}"
