"""Tira de 2 cm de alto, del ancho de su información (diseño propio)."""
import pymupdf

from src.core.config import PLANTILLA
from src.core.pdf.fuentes import NEGRITA, NORMAL
from src.core.pdf.medidas import CM
from src.core.pdf.texto import ajuste, escribir, medir, rango, una_linea
from src.core.producto import precio_texto, texto_de

ALTO_TIRA = 2 * CM
MARGEN_HOJA = 18
ALTO_LOGO = 12.0
PAD_TIRA = 5
HUECO_TIRA = 8
MIN_TIRA = 120
MIN_IZQ, MAX_IZQ = 60, 300
TAM_PRECIO = 30.0


def _ancho_precio(p, tam=TAM_PRECIO):
    texto, c = precio_texto(p)
    return medir(NEGRITA, texto, tam) + 1.5 + medir(NEGRITA, c, tam * 0.5)


def ancho_de_tira(p):
    """Ancho (en puntos) que necesita la información de un producto en su tira."""
    w_nombre = medir(NEGRITA, texto_de(p, "nombre"), 12)
    detalle = texto_de(p, "detalle")
    w_det = medir(NORMAL, detalle, 7.5) if detalle else 0
    codigo, medida = texto_de(p, "codigo"), texto_de(p, "medida")
    w_fila = medir(NORMAL, codigo, 8) + (6 + medir(NORMAL, medida, 8) if codigo and medida else
                                          medir(NORMAL, medida, 8))
    aporte_det = w_det if w_det <= 200 else max(200, w_det / 2 + 10)
    izq = min(MAX_IZQ, max(MIN_IZQ, w_nombre, w_fila, aporte_det)) + 1
    return max(MIN_TIRA, 2 * PAD_TIRA + izq + HUECO_TIRA + _ancho_precio(p))


def dibujar_tira(page, plantilla, r, p):
    """Dibuja una etiqueta de 2 cm de alto dentro del rectángulo r (su ancho ya se calculó)."""
    W = r.width
    page.draw_rect(r, color=(0.72, 0.72, 0.72), width=0.4)

    esc = ALTO_LOGO / 19.5
    ancho_logo = 70.5 * esc
    cx = r.x0 + W / 2
    logo = pymupdf.Rect(cx - ancho_logo / 2, r.y0 + 1.5, cx + ancho_logo / 2, r.y0 + 1.5 + ALTO_LOGO)
    b0, b1 = logo.y0 + (26.7 - 22.3) * esc, logo.y0 + (36.15 - 22.3) * esc
    page.show_pdf_page(logo, plantilla, 0, clip=pymupdf.Rect(266.7, 22.3, 337.2, 41.8))
    page.draw_rect(pymupdf.Rect(r.x0 + 4, b0, logo.x0, b1), color=None, fill=(0, 0, 0))
    page.draw_rect(pymupdf.Rect(logo.x1, b0, r.x1 - 4, b1), color=None, fill=(0, 0, 0))

    pad = PAD_TIRA
    x_izq = r.x0 + pad
    ancho_precio = _ancho_precio(p)
    ancho_izq = W - 2 * pad - HUECO_TIRA - ancho_precio
    base_inferior = r.y1 - 4.5

    rg_n, tam_n = ajuste(NEGRITA, p["nombre"], ancho_izq,
                          [(rango(12, 8), 1), (rango(9.5, 6.5), 2)])
    y = r.y0 + (25 if len(rg_n) <= 1 else 22)
    for i, linea in enumerate(rg_n):
        escribir(page, NEGRITA, x_izq, y + i * tam_n * 1.1, linea, tam_n)
    ultimo = y + max(0, len(rg_n) - 1) * tam_n * 1.1

    if len(rg_n) <= 1:
        fases = [(rango(7.5, 6), 1), (rango(6.5, 5.5), 2)]
    else:
        fases = [(rango(7.5, 5.5), 1)]
    rg_d, tam_d = ajuste(NORMAL, p["detalle"], ancho_izq, fases)
    for i, linea in enumerate(rg_d):
        escribir(page, NORMAL, x_izq, ultimo + 8.5 + i * tam_d * 1.15, linea, tam_d)

    codigo, medida = texto_de(p, "codigo"), texto_de(p, "medida")
    wc, wm = medir(NORMAL, codigo, 8), medir(NORMAL, medida, 8)
    tam_f = 8 if wc + wm + 6 <= ancho_izq else max(5.5, 8 * (ancho_izq - 6) / (wc + wm))
    codigo, tam_c = una_linea(NORMAL, codigo, ancho_izq * 0.6, tam_f, tam_f)
    escribir(page, NORMAL, x_izq, base_inferior, codigo, tam_c)
    medida, tam_m = una_linea(NORMAL, medida, max(ancho_izq - medir(NORMAL, codigo, tam_c) - 6, 20), tam_f, tam_f)
    escribir(page, NORMAL, x_izq + ancho_izq - medir(NORMAL, medida, tam_m), base_inferior, medida, tam_m)

    texto, c = precio_texto(p)
    tam = TAM_PRECIO
    while tam > 9 and medir(NEGRITA, texto, tam) + 1.5 + medir(NEGRITA, c, tam * 0.5) > ancho_precio + 0.5:
        tam -= 0.5
    base = r.y1 - 11
    x_cent = r.x1 - pad - medir(NEGRITA, c, tam * 0.5)
    escribir(page, NEGRITA, x_cent, base - 0.42 * tam, c, tam * 0.5)
    escribir(page, NEGRITA, x_cent - 1.5 - medir(NEGRITA, texto, tam), base, texto, tam)


def hojas_de_tiras(productos, apaisada=False):
    """Tiras de 2 cm de alto y del ancho de su información, una tras otra en hojas carta
    (verticales, o apaisadas si se pide)."""
    W, H = (792, 612) if apaisada else (612, 792)
    util = W - 2 * MARGEN_HOJA
    filas = int((H - 2 * MARGEN_HOJA) // ALTO_TIRA)
    y0 = (H - filas * ALTO_TIRA) / 2
    plantilla = pymupdf.open(PLANTILLA)
    salida = pymupdf.open()
    hoja, x, fila = None, 0.0, 0
    for p in productos:
        w = min(ancho_de_tira(p), util)
        if hoja is None:
            hoja, x, fila = salida.new_page(width=W, height=H), 0.0, 0
        elif x + w > util + 0.01:
            x, fila = 0.0, fila + 1
            if fila >= filas:
                hoja, fila = salida.new_page(width=W, height=H), 0
        r = pymupdf.Rect(MARGEN_HOJA + x, y0 + fila * ALTO_TIRA, MARGEN_HOJA + x + w, y0 + (fila + 1) * ALTO_TIRA)
        dibujar_tira(hoja, plantilla, r, p)
        x += w
    return salida
