import os

import pymupdf

from src.core.config import ASSETS


def cargar_fuente(archivos, interna):
    for archivo in archivos:
        ruta = os.path.join(ASSETS, archivo)
        if os.path.exists(ruta):
            return {"fontfile": ruta, "fontname": archivo[:-4].replace("-", ""),
                    "font": pymupdf.Font(fontfile=ruta)}
    return {"fontname": interna, "font": pymupdf.Font(interna)}

NEGRITA = cargar_fuente(["Araboto-Bold.ttf", "Roboto-Bold.ttf"], "hebo")
NORMAL = cargar_fuente(["Araboto-Normal.ttf", "Roboto-Regular.ttf"], "helv")
