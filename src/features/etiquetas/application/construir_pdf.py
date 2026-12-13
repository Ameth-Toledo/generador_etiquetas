"""Caso de uso: arma el PDF de etiquetas según el formato elegido."""
from src.features.etiquetas.infrastructure.renderers.cuadricula import DISENOS, hojas_en_cuadricula
from src.features.etiquetas.infrastructure.renderers.grande import VERTICALES, hojas_grandes, hojas_verticales
from src.features.etiquetas.infrastructure.renderers.plantilla_dos import hojas_de_dos
from src.features.etiquetas.infrastructure.renderers.tira import hojas_de_tiras

FORMATOS_PROPIOS = ("tira", "tirah", "grande", "grandev", *VERTICALES)


def construir_pdf(productos, por_hoja=2):
    """Devuelve el PDF como bytes (lo usa también la página web).

    por_hoja = "tira" -> tiras de 2 cm de alto y del ancho de su información (diseño propio, hoja carta vertical)
    por_hoja = "grande" -> etiquetas horizontales de 11.5 x 8.5 cm (diseño propio, 4 por hoja carta horizontal)
    por_hoja = 1  -> una etiqueta por hoja carta HORIZONTAL, agrandada a ~121 %
    por_hoja = "1v", "2v", "4v", "6v", "8v" -> etiquetas VERTICALES (diseño propio), ver VERTICALES en renderers/grande.py
    por_hoja = "grandev" -> etiquetas de 8.5 x 11.5 cm paradas, en hoja vertical
    por_hoja = "tirah"   -> las tiras de 2 cm en hoja carta horizontal
    por_hoja = 2  -> plantilla original (2 etiquetas grandes por hoja carta, vertical)
    por_hoja = 4  -> las mismas etiquetas al ~64 %, 2 columnas x 2 filas en hoja carta HORIZONTAL
    por_hoja = 6  -> las mismas etiquetas al ~49 %, 2 columnas x 3 filas en hoja carta vertical
    por_hoja = 8  -> las mismas etiquetas al 50 %, 2 columnas x 4 filas en hoja carta vertical
    """
    if por_hoja == "tira":
        doc = hojas_de_tiras(productos)
    elif por_hoja == "tirah":
        doc = hojas_de_tiras(productos, apaisada=True)
    elif por_hoja in VERTICALES:
        doc = hojas_verticales(productos, *VERTICALES[por_hoja])
    elif por_hoja in ("grande", "grandev"):
        doc = hojas_grandes(productos, vertical=por_hoja == "grandev")
    elif por_hoja in DISENOS:
        doc = hojas_en_cuadricula(productos, por_hoja)
    else:
        doc = hojas_de_dos(productos)
    try:
        doc.subset_fonts()
    except Exception:
        pass
    return doc.tobytes(garbage=4, deflate=True)
