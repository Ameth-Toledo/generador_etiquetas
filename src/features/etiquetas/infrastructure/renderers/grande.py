"""Etiqueta de 11.5 x 8.5 cm (o parada, de 8.5 x 11.5 cm), 4 por hoja, y las etiquetas verticales en cuadrícula."""
import pymupdf

from src.core.config import PLANTILLA
from src.core.pdf.fuentes import NEGRITA, NORMAL
from src.core.pdf.medidas import CM
from src.core.pdf.texto import ajuste, escribir, medir, rango, una_linea
from src.core.producto import precio_texto, texto_de

ANCHO_GRANDE = 11.5 * CM
ALTO_GRANDE = 8.5 * CM
PAD_GRANDE = 10
GROSOR_BARRA = 5.0
CLIP_LOGO = (266.7, 22.3, 337.2, 41.8)
CLIP_LEMA = (225.5, 357.5, 391.0, 371.5)


APAISADA = dict(logo=7, alto_logo=22.0, nombre=(33, 89), fases_nombre=[(rango(22, 15), 2), (rango(15, 12), 3)],
                detalle=(89, 132), fases_detalle=[(rango(13, 10), 2), (rango(10, 9), 3), (rango(9, 8), 4)],
                codigo=147, precio=184, tam_precio=70, lema=20)
VERTICAL = dict(logo=9, alto_logo=25.0, nombre=(42, 122), fases_nombre=[(rango(22, 12), 3)],
                detalle=(126, 190), fases_detalle=[(rango(13, 8), 4)],
                codigo=205, precio=247, tam_precio=74, lema=28)


def _cortar_palabras(f, texto, ancho, tam):
    """Trocea las palabras que ni solas caben en un renglón, para que nada se salga."""
    trozos = []
    for palabra in str(texto or "").split():
        while len(palabra) > 1 and medir(f, palabra, tam) > ancho:
            n = 1
            while medir(f, palabra[:n + 1], tam) <= ancho:
                n += 1
            trozos.append(palabra[:n])
            palabra = palabra[n:]
        trozos.append(palabra)
    return " ".join(trozos)


def _bloque_centrado(page, f, texto, r, arriba, abajo, fases):
    """Escribe un texto de varios renglones, centrado a lo ancho y a lo alto de su zona."""
    ancho = r.width - 2 * PAD_GRANDE
    texto = _cortar_palabras(f, texto, ancho, fases[-1][0][-1])
    rg, tam = ajuste(f, texto, ancho, fases)
    if not rg:
        return
    paso = tam * 1.16
    y = r.y0 + (arriba + abajo) / 2 - (len(rg) - 1) * paso / 2 + tam * 0.36
    for i, linea in enumerate(rg):
        escribir(page, f, r.x0 + (r.width - medir(f, linea, tam)) / 2, y + i * paso, linea, tam)


def dibujar_grande(page, plantilla, r, p, m=APAISADA, guia=True):
    """Dibuja una etiqueta dentro del rectángulo r con las medidas m (APAISADA o VERTICAL)."""
    cx = r.x0 + r.width / 2
    ancho = r.width - 2 * PAD_GRANDE
    if guia:
        page.draw_rect(r, color=(0.72, 0.72, 0.72), width=0.4)

    alto_logo = m["alto_logo"]
    esc = alto_logo / 19.5
    logo = pymupdf.Rect(cx - 70.5 * esc / 2, r.y0 + m["logo"], cx + 70.5 * esc / 2, r.y0 + m["logo"] + alto_logo)
    medio = logo.y0 + ((26.7 + 36.15) / 2 - 22.3) * esc
    b0, b1 = medio - GROSOR_BARRA / 2, medio + GROSOR_BARRA / 2
    page.show_pdf_page(logo, plantilla, 0, clip=pymupdf.Rect(*CLIP_LOGO))
    page.draw_rect(pymupdf.Rect(r.x0 + PAD_GRANDE, b0, logo.x0, b1), color=None, fill=(0, 0, 0))
    page.draw_rect(pymupdf.Rect(logo.x1, b0, r.x1 - PAD_GRANDE, b1), color=None, fill=(0, 0, 0))

    _bloque_centrado(page, NEGRITA, p.get("nombre", ""), r, *m["nombre"], m["fases_nombre"])
    _bloque_centrado(page, NORMAL, p.get("detalle", ""), r, *m["detalle"], m["fases_detalle"])

    codigo, medida = texto_de(p, "codigo"), texto_de(p, "medida")
    juntos = medir(NORMAL, codigo, 12) + medir(NORMAL, medida, 12)
    tam = max(8, min(12, 12 * (ancho - 10) / juntos)) if juntos else 12
    wc, wm = medir(NORMAL, codigo, tam), medir(NORMAL, medida, tam)
    mitad = (ancho - 10) / 2
    max_c = max(mitad, ancho - 10 - wm)
    codigo, tam_c = una_linea(NORMAL, codigo, max_c, tam, tam)
    medida, tam_m = una_linea(NORMAL, medida, ancho - 10 - min(wc, max_c, medir(NORMAL, codigo, tam)), tam, tam)
    base = r.y0 + m["codigo"]
    escribir(page, NORMAL, r.x0 + PAD_GRANDE, base, codigo, tam_c)
    escribir(page, NORMAL, r.x1 - PAD_GRANDE - medir(NORMAL, medida, tam_m), base, medida, tam_m)

    texto, c = precio_texto(p)
    hueco = 1.5
    w1 = medir(NEGRITA, texto, 1) + medir(NEGRITA, c, 0.5)
    tam = min(m["tam_precio"], (ancho - hueco) / w1)
    x = cx - (tam * w1 + hueco) / 2
    base = r.y0 + m["precio"] + tam * 0.36
    escribir(page, NEGRITA, x, base, texto, tam)
    escribir(page, NEGRITA, x + medir(NEGRITA, texto, tam) + hueco, base - 0.36 * tam, c, tam * 0.5)

    ancho_lema, alto_lema = 165.5 * 0.85, 14 * 0.85
    lema = pymupdf.Rect(cx - ancho_lema / 2, r.y1 - m["lema"], cx + ancho_lema / 2, r.y1 - m["lema"] + alto_lema)
    page.show_pdf_page(lema, plantilla, 0, clip=pymupdf.Rect(*CLIP_LEMA))
    y = lema.y0 + lema.height / 2 + 0.5
    page.draw_line((r.x0 + PAD_GRANDE, y), (lema.x0 - 3, y), width=1.2)
    page.draw_line((lema.x1 + 3, y), (r.x1 - PAD_GRANDE, y), width=1.2)


def hojas_grandes(productos, vertical=False):
    """Etiquetas de 11.5 x 8.5 cm (hoja carta horizontal) o paradas de 8.5 x 11.5 cm (hoja vertical):
    4 por hoja, sin separación entre ellas."""
    W, H = (612, 792) if vertical else (792, 612)
    ancho, alto = (ALTO_GRANDE, ANCHO_GRANDE) if vertical else (ANCHO_GRANDE, ALTO_GRANDE)
    medidas = VERTICAL if vertical else APAISADA
    x0, y0 = (W - 2 * ancho) / 2, (H - 2 * alto) / 2
    plantilla = pymupdf.open(PLANTILLA)
    salida = pymupdf.open()
    for k, p in enumerate(productos):
        if k % 4 == 0:
            hoja = salida.new_page(width=W, height=H)
        fila, col = divmod(k % 4, 2)
        x, y = x0 + col * ancho, y0 + fila * alto
        dibujar_grande(hoja, plantilla, pymupdf.Rect(x, y, x + ancho, y + alto), p, medidas)
    return salida


VERTICALES = {
    "1v": (1, 1, False, 24),
    "2v": (2, 1, True, 12),
    "4v": (2, 2, False, 8),
    "6v": (3, 2, True, 6),
    "8v": (4, 2, True, 5),
}


def hojas_verticales(productos, columnas, filas, horizontal, margen):
    """Etiquetas verticales en cuadrícula: cada una se dibuja chica y se ajusta a su hueco (son vectores)."""
    ancho, alto = ALTO_GRANDE, ANCHO_GRANDE
    por_pagina = columnas * filas
    plantilla = pymupdf.open(PLANTILLA)
    origen = pymupdf.open()
    for p in productos:
        pg = origen.new_page(width=ancho, height=alto)
        dibujar_grande(pg, plantilla, pg.rect, p, VERTICAL, guia=por_pagina > 1)
    W, H = (792, 612) if horizontal else (612, 792)
    cw, ch = W / columnas, H / filas
    salida = pymupdf.open()
    for k in range(len(productos)):
        if k % por_pagina == 0:
            hoja = salida.new_page(width=W, height=H)
        fila, col = divmod(k % por_pagina, columnas)
        destino = pymupdf.Rect(col * cw + margen, fila * ch + margen,
                               (col + 1) * cw - margen, (fila + 1) * ch - margen)
        hoja.show_pdf_page(destino, origen, k)
    return salida
