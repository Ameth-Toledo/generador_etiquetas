import io
import math

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from src.features.documentos.domain.documento import FUENTE

ANCHO = 13.333
ALTO = 7.5
MARGEN = 0.6
UTIL = ANCHO - 2 * MARGEN
INICIO_Y = 1.55
FIN_Y = 7.0
NEGRO = RGBColor(0x11, 0x11, 0x11)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
TAM_TEXTO = 18
RENGLON = 0.33
CARACTERES = 80


def _caja(diapositiva, x, y, ancho, alto, texto, tam, negrita=False, color=NEGRO, centrado=False):
    caja = diapositiva.shapes.add_textbox(Inches(x), Inches(y), Inches(ancho), Inches(alto))
    marco = caja.text_frame
    marco.word_wrap = True
    parrafo = marco.paragraphs[0]
    corrida = parrafo.add_run()
    corrida.text = texto
    corrida.font.name = FUENTE
    corrida.font.size = Pt(tam)
    corrida.font.bold = negrita
    corrida.font.color.rgb = color
    if centrado:
        parrafo.alignment = PP_ALIGN.CENTER
    return caja


class _Armador:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(ANCHO)
        self.prs.slide_height = Inches(ALTO)
        self.diapositiva = None
        self.y = INICIO_Y
        self.titulo = ""

    def portada(self, titulo):
        d = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        franja = d.shapes.add_shape(1, 0, Inches(2.6), Inches(ANCHO), Inches(2.2))
        franja.fill.solid()
        franja.fill.fore_color.rgb = NEGRO
        franja.line.fill.background()
        _caja(d, MARGEN, 3.05, UTIL, 1.4, titulo, 40, True, BLANCO, True)

    def nueva(self, titulo, continuacion=False):
        self.titulo = titulo
        d = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        _caja(d, MARGEN, 0.4, UTIL, 0.8, titulo + (" (cont.)" if continuacion else ""), 30, True)
        linea = d.shapes.add_shape(1, Inches(MARGEN), Inches(1.25), Inches(UTIL), Inches(0.05))
        linea.fill.solid()
        linea.fill.fore_color.rgb = NEGRO
        linea.line.fill.background()
        self.diapositiva = d
        self.y = INICIO_Y

    def asegurar(self, alto):
        if self.diapositiva is None:
            self.nueva(self.titulo)
        elif self.y + alto > FIN_Y:
            self.nueva(self.titulo, True)

    def renglones_libres(self):
        return max(1, int((FIN_Y - self.y) // RENGLON))

    def texto(self, parrafo, prefijo=""):
        palabras = (prefijo + parrafo).split()
        while palabras:
            self.asegurar(RENGLON)
            maximo = self.renglones_libres() * CARACTERES
            tomadas, largo = [], 0
            while palabras and largo + len(palabras[0]) + 1 <= maximo:
                largo += len(palabras[0]) + 1
                tomadas.append(palabras.pop(0))
            if not tomadas:
                tomadas.append(palabras.pop(0)[:maximo])
            texto = " ".join(tomadas)
            renglones = max(1, math.ceil(len(texto) / CARACTERES))
            alto = renglones * RENGLON + 0.08
            _caja(self.diapositiva, MARGEN, self.y, UTIL, alto, texto, TAM_TEXTO)
            self.y += alto
            if palabras:
                self.nueva(self.titulo, True)

    def tabla(self, columnas, filas):
        ancho_col = UTIL / len(columnas)
        por_renglon = max(4, int(ancho_col * 8.6))
        tam = 14 if len(columnas) <= 6 else 11
        por_renglon = int(por_renglon * (14 / tam))

        def alto_fila(celdas):
            return max(1, max(math.ceil(len(c) / por_renglon) for c in celdas)) * 0.27 + 0.16

        pendientes = list(filas) or [[""] * len(columnas)]
        while pendientes:
            self.asegurar(alto_fila(columnas) + alto_fila(pendientes[0]))
            cupo = FIN_Y - self.y - alto_fila(columnas)
            lote, usado = [], 0.0
            while pendientes and usado + alto_fila(pendientes[0]) <= cupo:
                usado += alto_fila(pendientes[0])
                lote.append(pendientes.pop(0))
            if not lote:
                lote.append(pendientes.pop(0))
            alto_total = alto_fila(columnas) + sum(alto_fila(f) for f in lote)
            forma = self.diapositiva.shapes.add_table(len(lote) + 1, len(columnas), Inches(MARGEN), Inches(self.y),
                                                      Inches(UTIL), Inches(alto_total))
            tabla = forma.table
            for c, nombre in enumerate(columnas):
                tabla.columns[c].width = Inches(ancho_col)
                celda = tabla.cell(0, c)
                celda.text = nombre
                celda.fill.solid()
                celda.fill.fore_color.rgb = NEGRO
                for p in celda.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FUENTE, Pt(tam), True, BLANCO
            tabla.rows[0].height = Inches(alto_fila(columnas))
            for i, datos in enumerate(lote, 1):
                tabla.rows[i].height = Inches(alto_fila(datos))
                for c, valor in enumerate(datos):
                    celda = tabla.cell(i, c)
                    celda.text = valor
                    celda.fill.solid()
                    celda.fill.fore_color.rgb = BLANCO if i % 2 else RGBColor(0xEE, 0xEE, 0xEE)
                    for p in celda.text_frame.paragraphs:
                        for r in p.runs:
                            r.font.name, r.font.size, r.font.color.rgb = FUENTE, Pt(tam), NEGRO
            self.y += alto_total + 0.2
            if pendientes:
                self.nueva(self.titulo, True)


def renderizar(doc):
    a = _Armador()
    a.portada(doc["titulo"])
    a.titulo = doc["titulo"]
    for s in doc["secciones"]:
        if s["tipo"] == "subtitulo":
            a.nueva(s["texto"])
        elif s["tipo"] == "texto":
            for linea in s["texto"].split("\n"):
                if linea.strip():
                    a.texto(linea)
        elif s["tipo"] == "lista":
            for item in s["items"]:
                a.texto(item, "- ")
        else:
            a.tabla(s["columnas"], s["filas"])
    salida = io.BytesIO()
    a.prs.save(salida)
    return salida.getvalue()
