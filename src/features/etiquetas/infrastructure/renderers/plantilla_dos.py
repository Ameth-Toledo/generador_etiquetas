"""Plantilla original de Canva: 2 etiquetas por hoja carta vertical."""
import pymupdf

from src.core.config import PLANTILLA
from src.core.pdf.fuentes import NEGRITA, NORMAL
from src.core.pdf.texto import ajustar, escribir, medir, partir_renglones
from src.core.producto import separar_precio

CENTRO = 309
ETIQUETAS = [
    dict(nombre=101.9, detalle=144.4, codigo=189.8, medida=192.4, precio=298.8, cent=254.5,
         borrar=[(290, 55, 330, 120), (295, 115, 322, 156), (120, 160, 160, 202),
                 (435, 163, 460, 204), (270, 195, 345, 335), (475, 200, 556, 275)]),
    dict(nombre=473.4, detalle=516.3, codigo=562.7, medida=565.3, precio=677.3, cent=635.6,
         borrar=[(290, 427, 330, 492), (295, 487, 322, 528), (120, 533, 160, 575),
                 (435, 536, 460, 577), (265, 572, 342, 714), (475, 581, 556, 656)]),
]


def llenar_etiqueta(page, pos, p):
    if p is None:
        return
    nombre = p["nombre"]
    tam = ajustar(NEGRITA, nombre, 44, 455)
    escribir(page, NEGRITA, CENTRO - medir(NEGRITA, nombre, tam) / 2, pos["nombre"], nombre, tam)

    detalle = " ".join(p["detalle"].split())
    ancho_det = 380
    if medir(NORMAL, detalle, 22) <= ancho_det:
        tam = ajustar(NORMAL, detalle, 27.4, ancho_det)
        escribir(page, NORMAL, CENTRO - medir(NORMAL, detalle, tam) / 2, pos["detalle"], detalle, tam)
    else:
        tam = 21
        while tam > 11 and len(partir_renglones(detalle, tam, ancho_det)) > 2:
            tam -= 1
        renglones = partir_renglones(detalle, tam, ancho_det)[:2]
        if len(renglones) == 2 and medir(NORMAL, renglones[1], tam) > ancho_det:
            r = renglones[1]
            while r and medir(NORMAL, r + "...", tam) > ancho_det:
                r = r[:-1]
            renglones[1] = r.rstrip() + "..."
        base_y = pos["detalle"] - 10
        for n, r in enumerate(renglones):
            escribir(page, NORMAL, CENTRO - medir(NORMAL, r, tam) / 2, base_y + n * (tam + 2), r, tam)

    codigo = p["codigo"]
    tam = ajustar(NORMAL, codigo, 27.4, 150)
    escribir(page, NORMAL, 138 - medir(NORMAL, codigo, tam) / 2, pos["codigo"], codigo, tam)

    medida = p["medida"]
    tam = ajustar(NORMAL, medida, 27.4, 230)
    escribir(page, NORMAL, 552 - medir(NORMAL, medida, tam), pos["medida"], medida, tam)

    entero, cent = separar_precio(p["precio"])
    texto = "$" + entero
    tam = ajustar(NEGRITA, texto, 107.7, 335)
    ancho_precio = medir(NEGRITA, texto, tam)
    x = CENTRO - 5 - ancho_precio / 2
    escribir(page, NEGRITA, x, pos["precio"], texto, tam)
    c = "." + cent
    x_cent = min(x + ancho_precio + 18, 552 - medir(NEGRITA, c, 54.3))
    escribir(page, NEGRITA, x_cent, pos["cent"], c, 54.3)


def hojas_de_dos(productos, solo_arriba=False):
    plantilla = pymupdf.open(PLANTILLA)
    base = plantilla[0]
    for pos in ETIQUETAS:
        for r in pos["borrar"]:
            base.add_redact_annot(pymupdf.Rect(*r))
    base.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    salida = pymupdf.open()
    paso = 1 if solo_arriba else 2
    for i in range(0, len(productos), paso):
        salida.insert_pdf(plantilla, from_page=0, to_page=0)
        page = salida[-1]
        par = productos[i:i + paso] + [None] * (2 - len(productos[i:i + paso]))
        for pos, prod in zip(ETIQUETAS, par):
            llenar_etiqueta(page, pos, prod)
    return salida
