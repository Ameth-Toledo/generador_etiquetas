import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from src.features.documentos.domain.documento import FUENTE

NEGRO = PatternFill("solid", fgColor="111111")
LINEA = Side(style="thin", color="999999")


def _poner(hoja, fila, columna, valor, **estilo):
    celda = hoja.cell(row=fila, column=columna, value=valor)
    celda.data_type = "s"
    estilo.setdefault("font", Font(name=FUENTE))
    for clave, v in estilo.items():
        setattr(celda, clave, v)
    return celda


def renderizar(doc):
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Documento"
    anchos = {}
    fila = 1
    _poner(hoja, fila, 1, doc["titulo"], font=Font(name=FUENTE, bold=True, size=16))
    fila += 2
    for s in doc["secciones"]:
        if s["tipo"] == "subtitulo":
            _poner(hoja, fila, 1, s["texto"], font=Font(name=FUENTE, bold=True, size=13))
            fila += 1
        elif s["tipo"] == "texto":
            for linea in s["texto"].split("\n"):
                if linea.strip():
                    _poner(hoja, fila, 1, linea)
                    fila += 1
            fila += 1
        elif s["tipo"] == "lista":
            for item in s["items"]:
                _poner(hoja, fila, 1, "- " + item)
                fila += 1
            fila += 1
        else:
            for c, nombre in enumerate(s["columnas"], 1):
                _poner(hoja, fila, c, nombre, font=Font(name=FUENTE, bold=True, color="FFFFFF"), fill=NEGRO,
                       alignment=Alignment(wrap_text=True, vertical="center"),
                       border=Border(left=LINEA, right=LINEA, top=LINEA, bottom=LINEA))
                anchos[c] = max(anchos.get(c, 10), min(round(len(nombre) * 1.2) + 2, 55))
            fila += 1
            for datos in s["filas"]:
                for c, valor in enumerate(datos, 1):
                    _poner(hoja, fila, c, valor, alignment=Alignment(wrap_text=True, vertical="top"),
                           border=Border(left=LINEA, right=LINEA, top=LINEA, bottom=LINEA))
                    anchos[c] = max(anchos.get(c, 10), min(round(len(valor) * 1.2) + 2, 55))
                fila += 1
            fila += 1
    for c, ancho in anchos.items():
        hoja.column_dimensions[get_column_letter(c)].width = ancho
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()
