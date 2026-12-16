import html
import io

import pymupdf

from src.core.config import ASSETS, PLANTILLA
from src.core.pdf.banda import dibujar_banda
from src.core.pdf.fuentes import cargar_fuente
from src.core.pdf.texto import escribir, medir

POPPINS = cargar_fuente(["Poppins-Regular.ttf"], "helv")
PAGINA = pymupdf.paper_rect("letter")
MARGENES = (50, 92, -50, -58)
CSS = """
@font-face { font-family: poppins; src: url(Poppins-Regular.ttf); }
@font-face { font-family: poppins; font-weight: bold; src: url(Poppins-Bold.ttf); }
body { font-family: poppins; font-size: 11pt; color: #111111; }
h1 { font-size: 22pt; margin: 0 0 10pt 0; }
h2 { font-size: 15pt; margin: 14pt 0 4pt 0; }
p { margin: 0 0 6pt 0; }
ul { margin: 0 0 8pt 14pt; }
li { margin: 0 0 2pt 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 10pt 0; }
th { text-align: left; padding: 4pt; border-top: 2pt solid #111111; border-bottom: 2pt solid #111111; border-left: 0.5pt solid #999999; border-right: 0.5pt solid #999999; }
td { padding: 4pt; border: 0.5pt solid #999999; }
"""


def _e(texto):
    return html.escape(texto, quote=False)


def _html(doc):
    partes = [f"<h1>{_e(doc['titulo'])}</h1>"]
    for s in doc["secciones"]:
        if s["tipo"] == "subtitulo":
            partes.append(f"<h2>{_e(s['texto'])}</h2>")
        elif s["tipo"] == "texto":
            partes += [f"<p>{_e(linea)}</p>" for linea in s["texto"].split("\n") if linea.strip()]
        elif s["tipo"] == "lista":
            partes.append("<ul>" + "".join(f"<li>{_e(i)}</li>" for i in s["items"]) + "</ul>")
        else:
            cabeza = "".join(f"<th>{_e(c)}</th>" for c in s["columnas"])
            cuerpo = "".join("<tr>" + "".join(f"<td>{_e(c)}</td>" for c in fila) + "</tr>" for fila in s["filas"])
            partes.append(f"<table><tr>{cabeza}</tr>{cuerpo}</table>")
    return "<body>" + "".join(partes) + "</body>"


def renderizar(doc):
    historia = pymupdf.Story(html=_html(doc), user_css=CSS, archive=pymupdf.Archive(ASSETS))
    salida = io.BytesIO()
    escritor = pymupdf.DocumentWriter(salida)
    caja = PAGINA + MARGENES
    historia.write(escritor, lambda n, lleno: (PAGINA, caja, None))
    escritor.close()
    pdf = pymupdf.open("pdf", salida.getvalue())
    plantilla = pymupdf.open(PLANTILLA)
    total = len(pdf)
    for i, pagina in enumerate(pdf):
        dibujar_banda(pagina, plantilla, caja.x0, caja.x1, 30)
        numero = f"{i + 1} / {total}"
        escribir(pagina, POPPINS, (PAGINA.width - medir(POPPINS, numero, 9)) / 2, PAGINA.height - 30, numero, 9)
    try:
        pdf.subset_fonts()
    except Exception:
        pass
    return pdf.tobytes(garbage=4, deflate=True)
