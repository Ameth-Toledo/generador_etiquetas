import os
from functools import lru_cache

import pymupdf

from src.core.config import ASSETS

LOGO = os.path.join(ASSETS, "logo-etiquetas.png")


@lru_cache(maxsize=4)
def _icono(tam):
    doc = pymupdf.open()
    pg = doc.new_page(width=tam, height=tam)
    ruta = LOGO
    if os.path.exists(ruta):
        m = tam * 0.05
        pg.insert_image(pymupdf.Rect(m, m, tam - m, tam - m), filename=ruta, keep_proportion=True)
        return pg.get_pixmap(alpha=True).tobytes("png")
    else:
        pg.draw_rect(pg.rect, color=None, fill=(0.31, 0.49, 1.0))
        size = tam * 0.6
        ancho = pymupdf.get_text_length("E", fontname="hebo", fontsize=size)
        pg.insert_text(((tam - ancho) / 2, tam / 2 + size * 0.35), "E",
                       fontname="hebo", fontsize=size, color=(1, 1, 1))
    return pg.get_pixmap(alpha=False).tobytes("png")
