from src.features.etiquetas.infrastructure.renderers.cuadricula import DISENOS, hojas_en_cuadricula
from src.features.etiquetas.infrastructure.renderers.grande import VERTICALES, hojas_grandes, hojas_verticales
from src.features.etiquetas.infrastructure.renderers.plantilla_dos import hojas_de_dos
from src.features.etiquetas.infrastructure.renderers.tira import hojas_de_tiras

FORMATOS_PROPIOS = ("tira", "tirah", "grande", "grandev", *VERTICALES)


def construir_pdf(productos, por_hoja=2):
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
