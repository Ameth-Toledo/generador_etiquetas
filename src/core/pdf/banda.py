import pymupdf

from src.core.pdf.medidas import CLIP_LOGO


def dibujar_banda(page, plantilla, x0, x1, y, alto=22.0, grosor=4.0):
    escala = alto / 19.5
    ancho = 70.5 * escala
    centro = (x0 + x1) / 2
    logo = pymupdf.Rect(centro - ancho / 2, y, centro + ancho / 2, y + alto)
    medio = y + ((26.7 + 36.15) / 2 - 22.3) * escala
    page.show_pdf_page(logo, plantilla, 0, clip=pymupdf.Rect(*CLIP_LOGO))
    page.draw_rect(pymupdf.Rect(x0, medio - grosor / 2, logo.x0, medio + grosor / 2), color=None, fill=(0, 0, 0))
    page.draw_rect(pymupdf.Rect(logo.x1, medio - grosor / 2, x1, medio + grosor / 2), color=None, fill=(0, 0, 0))
