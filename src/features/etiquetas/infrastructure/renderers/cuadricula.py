"""Las etiquetas de la plantilla original, reducidas y acomodadas en cuadrícula (1, 4, 6 u 8 por hoja)."""
import pymupdf

from src.features.etiquetas.infrastructure.renderers.plantilla_dos import hojas_de_dos

DISENOS = {
    1: (1, 1, True, 24),
    4: (2, 2, True, 8),
    6: (2, 3, False, 4),
    8: (2, 4, False, 6),
}


def cuadricula(doc2, n, columnas, filas, horizontal, margen):
    """Toma las etiquetas ya llenas (una por hoja de origen) y las reduce para acomodarlas
    en una cuadrícula de columnas x filas. Es el mismo diseño en vectores, solo más chico."""
    w0, h0 = doc2[0].rect.width, doc2[0].rect.height
    W, H = (h0, w0) if horizontal else (w0, h0)
    por_pagina = columnas * filas
    salida = pymupdf.open()
    for k in range(n):
        if k % por_pagina == 0:
            hoja = salida.new_page(width=W, height=H)
        fila, col = divmod(k % por_pagina, columnas)
        cw, ch = W / columnas, H / filas
        destino = pymupdf.Rect(col * cw + margen, fila * ch + margen,
                               (col + 1) * cw - margen, (fila + 1) * ch - margen)
        recorte = pymupdf.Rect(0, 0, w0, h0 / 2 - 8)
        hoja.show_pdf_page(destino, doc2, k, clip=recorte)
    return salida


def hojas_en_cuadricula(productos, por_hoja):
    columnas, filas, horizontal, margen = DISENOS[por_hoja]
    origen = hojas_de_dos(productos, solo_arriba=True)
    return cuadricula(origen, len(productos), columnas, filas, horizontal, margen)
