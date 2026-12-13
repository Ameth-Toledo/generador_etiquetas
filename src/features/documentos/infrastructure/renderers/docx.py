import io

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor


def _fondo_negro(celda):
    propiedades = celda._tc.get_or_add_tcPr()
    sombra = OxmlElement("w:shd")
    sombra.set(qn("w:val"), "clear")
    sombra.set(qn("w:color"), "auto")
    sombra.set(qn("w:fill"), "111111")
    propiedades.append(sombra)


def renderizar(doc):
    documento = Document()
    documento.add_heading(doc["titulo"], 0)
    for s in doc["secciones"]:
        if s["tipo"] == "subtitulo":
            documento.add_heading(s["texto"], 1)
        elif s["tipo"] == "texto":
            for linea in s["texto"].split("\n"):
                if linea.strip():
                    documento.add_paragraph(linea)
        elif s["tipo"] == "lista":
            for item in s["items"]:
                documento.add_paragraph(item, style="List Bullet")
        else:
            tabla = documento.add_table(rows=1, cols=len(s["columnas"]))
            tabla.style = "Table Grid"
            for celda, nombre in zip(tabla.rows[0].cells, s["columnas"]):
                celda.text = ""
                corrida = celda.paragraphs[0].add_run(nombre)
                corrida.bold = True
                corrida.font.color.rgb = RGBColor(255, 255, 255)
                _fondo_negro(celda)
            for datos in s["filas"]:
                fila = tabla.add_row()
                for celda, valor in zip(fila.cells, datos):
                    celda.text = valor
            documento.add_paragraph()
    salida = io.BytesIO()
    documento.save(salida)
    return salida.getvalue()
