"""
Llena tu plantilla de Canva (PRECIOS_ALEXIS.pdf) con los datos de cada producto.

Instalar:   pip install pymupdf
Usar:       python etiquetas.py                 -> te pide los datos
            python etiquetas.py productos.csv   -> lee un CSV
            (columnas: nombre,detalle,codigo,medida,precio)

Archivos junto al script:
  - PRECIOS_ALEXIS.pdf  (la plantilla, 1 página con 2 etiquetas)
  - Fuentes: Roboto-Bold.ttf y Roboto-Regular.ttf (muy parecida a la de Canva).
    Si pones Araboto-Bold.ttf y Araboto-Normal.ttf, usa esas primero.
    Si no hay ninguna, usa Helvetica.
"""
import csv
import os
import sys

import pymupdf

AQUI = os.path.dirname(os.path.abspath(__file__))
PLANTILLA = os.path.join(AQUI, "PRECIOS_ALEXIS.pdf")
SALIDA = os.path.join(AQUI, "etiquetas.pdf")

# ---- Fuentes -------------------------------------------------------------
def cargar_fuente(archivos, interna):
    """Usa el primer archivo de fuente que exista; si no, la interna (Helvetica)."""
    for archivo in archivos:
        ruta = os.path.join(AQUI, archivo)
        if os.path.exists(ruta):
            return {"fontfile": ruta, "fontname": archivo[:-4].replace("-", ""),
                    "font": pymupdf.Font(fontfile=ruta)}
    return {"fontname": interna, "font": pymupdf.Font(interna)}

NEGRITA = cargar_fuente(["Araboto-Bold.ttf", "Roboto-Bold.ttf"], "hebo")
NORMAL = cargar_fuente(["Araboto-Normal.ttf", "Roboto-Regular.ttf"], "helv")

# ---- Posiciones (puntos PDF) tomadas de tu plantilla ----------------------
CENTRO = 309
ETIQUETAS = [
    dict(nombre=101.9, detalle=144.4, codigo=189.8, medida=192.4, precio=298.8, cent=254.5,
         borrar=[(290, 55, 330, 120), (295, 115, 322, 156), (120, 160, 160, 202),
                 (435, 163, 460, 204), (270, 195, 345, 335), (475, 200, 556, 275)]),
    dict(nombre=473.4, detalle=516.3, codigo=562.7, medida=565.3, precio=677.3, cent=635.6,
         borrar=[(290, 427, 330, 492), (295, 487, 322, 528), (120, 533, 160, 575),
                 (435, 536, 460, 577), (265, 572, 342, 714), (475, 581, 556, 656)]),
]


def medir(f, texto, tam):
    return f["font"].text_length(texto, fontsize=tam)


def escribir(page, f, x, y, texto, tam):
    kw = {"fontfile": f["fontfile"]} if "fontfile" in f else {}
    page.insert_text((x, y), texto, fontname=f["fontname"], fontsize=tam, **kw)


def ajustar(f, texto, tam, max_ancho):
    while medir(f, texto, tam) > max_ancho and tam > 8:
        tam -= 0.5
    return tam


def partir_renglones(texto, tam, ancho_max, f=None):
    """Parte el texto en renglones por palabras, sin pasarse del ancho."""
    f = f or NORMAL
    renglones, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if actual and medir(f, prueba, tam) > ancho_max:
            renglones.append(actual)
            actual = palabra
        else:
            actual = prueba
    if actual:
        renglones.append(actual)
    return renglones


def separar_precio(valor):
    num = float(str(valor).replace("$", "").replace(",", "").strip())
    entero, cent = f"{num:.2f}".split(".")
    return f"{int(entero):,}", cent


def llenar_etiqueta(page, pos, p):
    # Dato nuevo (None = etiqueta vacía)
    if p is None:
        return
    nombre = p["nombre"]
    tam = ajustar(NEGRITA, nombre, 44, 455)
    escribir(page, NEGRITA, CENTRO - medir(NEGRITA, nombre, tam) / 2, pos["nombre"], nombre, tam)

    # Detalle: 1 renglón si cabe a buen tamaño; si es largo, 2 renglones más chicos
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

    # Código: centrado en su caja (a la izquierda)
    codigo = p["codigo"]
    tam = ajustar(NORMAL, codigo, 27.4, 150)
    escribir(page, NORMAL, 138 - medir(NORMAL, codigo, tam) / 2, pos["codigo"], codigo, tam)

    # Medida: alineada a la derecha
    medida = p["medida"]
    tam = ajustar(NORMAL, medida, 27.4, 230)
    escribir(page, NORMAL, 552 - medir(NORMAL, medida, tam), pos["medida"], medida, tam)

    # Precio: "$" + entero centrados; los centavos van pegados al final del número
    # (con tope en el borde derecho de la etiqueta, para los precios muy largos)
    entero, cent = separar_precio(p["precio"])
    texto = "$" + entero
    tam = ajustar(NEGRITA, texto, 107.7, 335)
    ancho_precio = medir(NEGRITA, texto, tam)
    x = CENTRO - 5 - ancho_precio / 2
    escribir(page, NEGRITA, x, pos["precio"], texto, tam)
    c = "." + cent
    x_cent = min(x + ancho_precio + 18, 552 - medir(NEGRITA, c, 54.3))
    escribir(page, NEGRITA, x_cent, pos["cent"], c, 54.3)


def construir_pdf(productos, por_hoja=2):
    """Devuelve el PDF como bytes (lo usa también la página web).

    por_hoja = "tira" -> tiras de 2 cm de alto y del ancho de su información (diseño propio, hoja carta vertical)
    por_hoja = "grande" -> etiquetas horizontales de 11.5 x 8.5 cm (diseño propio, 4 por hoja carta horizontal)
    por_hoja = 1  -> una etiqueta por hoja carta HORIZONTAL, agrandada a ~121 %
    por_hoja = "1v", "2v", "4v", "6v", "8v" -> etiquetas VERTICALES (diseño propio), ver VERTICALES
    por_hoja = "grandev" -> etiquetas de 8.5 x 11.5 cm paradas, en hoja vertical
    por_hoja = "tirah"   -> las tiras de 2 cm en hoja carta horizontal
    por_hoja = 2  -> plantilla original (2 etiquetas grandes por hoja carta, vertical)
    por_hoja = 4  -> las mismas etiquetas al ~64 %, 2 columnas x 2 filas en hoja carta HORIZONTAL
    por_hoja = 6  -> las mismas etiquetas al ~49 %, 2 columnas x 3 filas en hoja carta vertical
    por_hoja = 8  -> las mismas etiquetas al 50 %, 2 columnas x 4 filas en hoja carta vertical
    """
    if por_hoja == "tira":
        doc = _hojas_de_tiras(productos)
    elif por_hoja == "tirah":
        doc = _hojas_de_tiras(productos, apaisada=True)
    elif por_hoja in VERTICALES:
        doc = _hojas_verticales(productos, *VERTICALES[por_hoja])
    elif por_hoja in ("grande", "grandev"):
        doc = _hojas_grandes(productos, vertical=por_hoja == "grandev")
    elif por_hoja in DISENOS:
        columnas, filas, horizontal, margen = DISENOS[por_hoja]
        # Una hoja de origen por etiqueta, usando siempre el diseño de la etiqueta de arriba
        origen = _hojas_de_dos(productos, solo_arriba=True)
        doc = _cuadricula(origen, len(productos), columnas, filas, horizontal, margen)
    else:
        doc = _hojas_de_dos(productos)
    try:
        doc.subset_fonts()  # deja solo los caracteres usados de cada fuente
    except Exception:
        pass
    return doc.tobytes(garbage=4, deflate=True)


# ------------------------------------------------------------- Tiras de 2 cm ----
# Cada tira mide 2 cm de alto y de ancho lo que ocupe su información: cada producto tiene su
# propio ancho (un nombre corto sale angosto, uno largo sale más ancho). Se acomodan una tras
# otra en renglones de la hoja carta vertical.
CM = 72 / 2.54                 # puntos por centímetro
ALTO_TIRA = 2 * CM             # 2 cm de alto
MARGEN_HOJA = 18               # 0.25 pulgadas: lo que casi cualquier impresora respeta
ALTO_LOGO = 12.0               # alto del logo en la tira, en puntos
PAD_TIRA = 5                   # aire a los lados
HUECO_TIRA = 8                 # espacio entre los textos y el precio
MIN_TIRA = 120                 # ancho mínimo (~4.2 cm) para que quepa el logo con sus barras
MIN_IZQ, MAX_IZQ = 60, 300     # bloque de textos: de 2 cm a ~10.6 cm; si el texto es más largo se parte o se corta
TAM_PRECIO = 30.0


def _rango(mayor, menor, paso=0.5):
    out, v = [], mayor
    while v >= menor - 1e-9:
        out.append(v)
        v -= paso
    return out


def _ajuste(f, texto, ancho, fases):
    """Parte el texto en renglones. 'fases' = [(tamaños, máximo de renglones), ...]; se usa la primera
    en la que cabe completo. Si no cabe en ninguna, se corta con '...'. Devuelve (renglones, tamaño)."""
    texto = " ".join(str(texto or "").split())
    if not texto:
        return [], fases[0][0][0]
    for tamanos, maximo in fases:
        for tam in tamanos:
            rg = partir_renglones(texto, tam, ancho, f)
            if len(rg) <= maximo and all(medir(f, r, tam) <= ancho for r in rg):
                return rg, tam
    tamanos, maximo = fases[-1]
    tam = tamanos[-1]
    rg = partir_renglones(texto, tam, ancho, f)[:maximo] or [""]
    r = rg[-1]
    while r and medir(f, r + "...", tam) > ancho:
        r = r[:-1]
    rg[-1] = r.rstrip() + "..."
    return rg, tam


def _una_linea(f, texto, ancho, tam_max, tam_min):
    rg, tam = _ajuste(f, texto, ancho, [(_rango(tam_max, tam_min), 1)])
    return (rg[0] if rg else ""), tam


def _texto(p, clave):
    return " ".join(str(p.get(clave, "")).split())


def _precio_texto(p):
    entero, cent = separar_precio(p["precio"])
    return "$" + entero, "." + cent


def _ancho_precio(p, tam=TAM_PRECIO):
    texto, c = _precio_texto(p)
    return medir(NEGRITA, texto, tam) + 1.5 + medir(NEGRITA, c, tam * 0.5)


def ancho_de_tira(p):
    """Ancho (en puntos) que necesita la información de un producto en su tira."""
    w_nombre = medir(NEGRITA, _texto(p, "nombre"), 12)
    detalle = _texto(p, "detalle")
    w_det = medir(NORMAL, detalle, 7.5) if detalle else 0
    codigo, medida = _texto(p, "codigo"), _texto(p, "medida")
    w_fila = medir(NORMAL, codigo, 8) + (6 + medir(NORMAL, medida, 8) if codigo and medida else
                                          medir(NORMAL, medida, 8))
    # un detalle largo se puede partir en 2 renglones, así que no obliga a una tira larguísima
    aporte_det = w_det if w_det <= 200 else max(200, w_det / 2 + 10)
    izq = min(MAX_IZQ, max(MIN_IZQ, w_nombre, w_fila, aporte_det)) + 1
    return max(MIN_TIRA, 2 * PAD_TIRA + izq + HUECO_TIRA + _ancho_precio(p))


def _dibujar_tira(page, plantilla, r, p):
    """Dibuja una etiqueta de 2 cm de alto dentro del rectángulo r (su ancho ya se calculó)."""
    W = r.width
    page.draw_rect(r, color=(0.72, 0.72, 0.72), width=0.4)   # guía para cortar

    # Banda superior: el logo de tu plantilla y barras negras a sus lados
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
    ancho_izq = W - 2 * pad - HUECO_TIRA - ancho_precio    # zona de textos (izquierda)
    base_inferior = r.y1 - 4.5                              # renglón de código y medida

    # Nombre: 1 renglón (de 12 a 8 pt); si no cabe, 2 renglones más chicos
    rg_n, tam_n = _ajuste(NEGRITA, p["nombre"], ancho_izq,
                          [(_rango(12, 8), 1), (_rango(9.5, 6.5), 2)])
    y = r.y0 + (25 if len(rg_n) <= 1 else 22)
    for i, linea in enumerate(rg_n):
        escribir(page, NEGRITA, x_izq, y + i * tam_n * 1.1, linea, tam_n)
    ultimo = y + max(0, len(rg_n) - 1) * tam_n * 1.1

    # Detalle: debajo del nombre; 2 renglones solo si el nombre ocupó uno
    if len(rg_n) <= 1:
        fases = [(_rango(7.5, 6), 1), (_rango(6.5, 5.5), 2)]
    else:
        fases = [(_rango(7.5, 5.5), 1)]
    rg_d, tam_d = _ajuste(NORMAL, p["detalle"], ancho_izq, fases)
    for i, linea in enumerate(rg_d):
        escribir(page, NORMAL, x_izq, ultimo + 8.5 + i * tam_d * 1.15, linea, tam_d)

    # Código (izquierda) y medida (a la derecha de la zona de textos), con la misma letra
    codigo, medida = _texto(p, "codigo"), _texto(p, "medida")
    wc, wm = medir(NORMAL, codigo, 8), medir(NORMAL, medida, 8)
    tam_f = 8 if wc + wm + 6 <= ancho_izq else max(5.5, 8 * (ancho_izq - 6) / (wc + wm))
    codigo, tam_c = _una_linea(NORMAL, codigo, ancho_izq * 0.6, tam_f, tam_f)
    escribir(page, NORMAL, x_izq, base_inferior, codigo, tam_c)
    medida, tam_m = _una_linea(NORMAL, medida, max(ancho_izq - medir(NORMAL, codigo, tam_c) - 6, 20), tam_f, tam_f)
    escribir(page, NORMAL, x_izq + ancho_izq - medir(NORMAL, medida, tam_m), base_inferior, medida, tam_m)

    # Precio: a la derecha, con los centavos pegados al número
    texto, c = _precio_texto(p)
    tam = TAM_PRECIO
    while tam > 9 and medir(NEGRITA, texto, tam) + 1.5 + medir(NEGRITA, c, tam * 0.5) > ancho_precio + 0.5:
        tam -= 0.5
    base = r.y1 - 11
    x_cent = r.x1 - pad - medir(NEGRITA, c, tam * 0.5)
    escribir(page, NEGRITA, x_cent, base - 0.42 * tam, c, tam * 0.5)
    escribir(page, NEGRITA, x_cent - 1.5 - medir(NEGRITA, texto, tam), base, texto, tam)


def _hojas_de_tiras(productos, apaisada=False):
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
        elif x + w > util + 0.01:            # no cabe en este renglón: baja al siguiente
            x, fila = 0.0, fila + 1
            if fila >= filas:
                hoja, fila = salida.new_page(width=W, height=H), 0
        r = pymupdf.Rect(MARGEN_HOJA + x, y0 + fila * ALTO_TIRA, MARGEN_HOJA + x + w, y0 + (fila + 1) * ALTO_TIRA)
        _dibujar_tira(hoja, plantilla, r, p)
        x += w
    return salida


# ------------------------------------------------- Etiqueta de 11.5 x 8.5 cm ----
# Etiqueta horizontal (tipo cartel pequeño), 2 columnas x 2 filas centradas en hoja carta horizontal.
# Las posiciones "y" se miden desde el borde superior de cada etiqueta.
ANCHO_GRANDE = 11.5 * CM
ALTO_GRANDE = 8.5 * CM
PAD_GRANDE = 10                                  # aire a los lados
GROSOR_BARRA = 5.0                               # barras negras junto al logo
CLIP_LOGO = (266.7, 22.3, 337.2, 41.8)           # logo dentro de PRECIOS_ALEXIS.pdf
CLIP_LEMA = (225.5, 357.5, 391.0, 371.5)         # "¡El mayor surtido al menor precio!"


# Alturas de cada zona (desde arriba de la etiqueta; "lema" se mide desde abajo)
APAISADA = dict(logo=7, alto_logo=22.0, nombre=(33, 89), fases_nombre=[(_rango(22, 15), 2), (_rango(15, 12), 3)],
                detalle=(89, 132), fases_detalle=[(_rango(13, 10), 2), (_rango(10, 9), 3), (_rango(9, 8), 4)],
                codigo=147, precio=184, tam_precio=70, lema=20)
VERTICAL = dict(logo=9, alto_logo=25.0, nombre=(42, 122), fases_nombre=[(_rango(22, 12), 3)],
                detalle=(126, 190), fases_detalle=[(_rango(13, 8), 4)],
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
    texto = _cortar_palabras(f, texto, ancho, fases[-1][0][-1])   # con el tamaño más chico
    rg, tam = _ajuste(f, texto, ancho, fases)
    if not rg:
        return
    paso = tam * 1.16
    # primera línea base: centro de la zona, menos medio bloque, más ~la altura de las mayúsculas
    y = r.y0 + (arriba + abajo) / 2 - (len(rg) - 1) * paso / 2 + tam * 0.36
    for i, linea in enumerate(rg):
        escribir(page, f, r.x0 + (r.width - medir(f, linea, tam)) / 2, y + i * paso, linea, tam)


def _dibujar_grande(page, plantilla, r, p, m=APAISADA, guia=True):
    """Dibuja una etiqueta dentro del rectángulo r con las medidas m (APAISADA o VERTICAL)."""
    cx = r.x0 + r.width / 2
    ancho = r.width - 2 * PAD_GRANDE
    if guia:
        page.draw_rect(r, color=(0.72, 0.72, 0.72), width=0.4)   # guía para cortar

    # Banda superior: logo de la plantilla y barras negras a sus lados
    alto_logo = m["alto_logo"]
    esc = alto_logo / 19.5
    logo = pymupdf.Rect(cx - 70.5 * esc / 2, r.y0 + m["logo"], cx + 70.5 * esc / 2, r.y0 + m["logo"] + alto_logo)
    medio = logo.y0 + ((26.7 + 36.15) / 2 - 22.3) * esc    # misma altura que en la plantilla
    b0, b1 = medio - GROSOR_BARRA / 2, medio + GROSOR_BARRA / 2
    page.show_pdf_page(logo, plantilla, 0, clip=pymupdf.Rect(*CLIP_LOGO))
    page.draw_rect(pymupdf.Rect(r.x0 + PAD_GRANDE, b0, logo.x0, b1), color=None, fill=(0, 0, 0))
    page.draw_rect(pymupdf.Rect(logo.x1, b0, r.x1 - PAD_GRANDE, b1), color=None, fill=(0, 0, 0))

    # Nombre (hasta 3 renglones) y detalle (hasta 4)
    _bloque_centrado(page, NEGRITA, p.get("nombre", ""), r, *m["nombre"], m["fases_nombre"])
    _bloque_centrado(page, NORMAL, p.get("detalle", ""), r, *m["detalle"], m["fases_detalle"])

    # Código (izquierda) y medida (derecha). Si no caben juntos, se achican y al final se cortan
    codigo, medida = _texto(p, "codigo"), _texto(p, "medida")
    juntos = medir(NORMAL, codigo, 12) + medir(NORMAL, medida, 12)
    tam = max(8, min(12, 12 * (ancho - 10) / juntos)) if juntos else 12
    wc, wm = medir(NORMAL, codigo, tam), medir(NORMAL, medida, tam)
    mitad = (ancho - 10) / 2
    # el que necesite menos de la mitad le deja el sobrante al otro
    max_c = max(mitad, ancho - 10 - wm)
    codigo, tam_c = _una_linea(NORMAL, codigo, max_c, tam, tam)
    medida, tam_m = _una_linea(NORMAL, medida, ancho - 10 - min(wc, max_c, medir(NORMAL, codigo, tam)), tam, tam)
    base = r.y0 + m["codigo"]
    escribir(page, NORMAL, r.x0 + PAD_GRANDE, base, codigo, tam_c)
    escribir(page, NORMAL, r.x1 - PAD_GRANDE - medir(NORMAL, medida, tam_m), base, medida, tam_m)

    # Precio centrado, con los centavos más chicos, arriba y pegados al número
    texto, c = _precio_texto(p)
    hueco = 1.5
    w1 = medir(NEGRITA, texto, 1) + medir(NEGRITA, c, 0.5)   # ancho por cada punto de tamaño
    tam = min(m["tam_precio"], (ancho - hueco) / w1)
    x = cx - (tam * w1 + hueco) / 2
    base = r.y0 + m["precio"] + tam * 0.36                           # centrado en su zona aunque se achique
    escribir(page, NEGRITA, x, base, texto, tam)
    escribir(page, NEGRITA, x + medir(NEGRITA, texto, tam) + hueco, base - 0.36 * tam, c, tam * 0.5)

    # Pie: el lema de la plantilla con una línea a cada lado
    ancho_lema, alto_lema = 165.5 * 0.85, 14 * 0.85
    lema = pymupdf.Rect(cx - ancho_lema / 2, r.y1 - m["lema"], cx + ancho_lema / 2, r.y1 - m["lema"] + alto_lema)
    page.show_pdf_page(lema, plantilla, 0, clip=pymupdf.Rect(*CLIP_LEMA))
    y = lema.y0 + lema.height / 2 + 0.5
    page.draw_line((r.x0 + PAD_GRANDE, y), (lema.x0 - 3, y), width=1.2)
    page.draw_line((lema.x1 + 3, y), (r.x1 - PAD_GRANDE, y), width=1.2)


def _hojas_grandes(productos, vertical=False):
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
        _dibujar_grande(hoja, plantilla, pymupdf.Rect(x, y, x + ancho, y + alto), p, medidas)
    return salida


# formato vertical -> (columnas, filas, hoja horizontal, aire alrededor de cada etiqueta en puntos)
VERTICALES = {
    "1v": (1, 1, False, 24),
    "2v": (2, 1, True, 12),
    "4v": (2, 2, False, 8),
    "6v": (3, 2, True, 6),
    "8v": (4, 2, True, 5),
}


def _hojas_verticales(productos, columnas, filas, horizontal, margen):
    """Etiquetas verticales en cuadrícula: cada una se dibuja chica y se ajusta a su hueco (son vectores)."""
    ancho, alto = ALTO_GRANDE, ANCHO_GRANDE      # 8.5 x 11.5 cm
    por_pagina = columnas * filas
    plantilla = pymupdf.open(PLANTILLA)
    origen = pymupdf.open()
    for p in productos:
        pg = origen.new_page(width=ancho, height=alto)
        _dibujar_grande(pg, plantilla, pg.rect, p, VERTICAL, guia=por_pagina > 1)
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


# etiquetas por hoja -> (columnas, filas, hoja horizontal, aire alrededor de cada etiqueta en puntos)
DISENOS = {
    1: (1, 1, True, 24),
    4: (2, 2, True, 8),
    6: (2, 3, False, 4),
    8: (2, 4, False, 6),
}


def _cuadricula(doc2, n, columnas, filas, horizontal, margen):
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
        # La etiqueta de arriba de la hoja k. Se corta 8 pt antes de la mitad para que no
        # asome la punta del logo de la etiqueta de abajo.
        recorte = pymupdf.Rect(0, 0, w0, h0 / 2 - 8)
        hoja.show_pdf_page(destino, doc2, k, clip=recorte)
    return salida


def _hojas_de_dos(productos, solo_arriba=False):
    # Se limpia la plantilla UNA vez: borra solo los textos de ejemplo
    # (T, 1, 00, $, .18) y deja el diseño. Después se copia para cada hoja.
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


def generar(productos, por_hoja=2):
    datos = construir_pdf(productos, por_hoja)
    with open(SALIDA, "wb") as f:
        f.write(datos)
    print(f"\nListo: {SALIDA} ({len(productos)} etiquetas)")


def leer_csv(ruta):
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        return [{k: (r.get(k) or "").strip()
                 for k in ("nombre", "detalle", "codigo", "medida", "precio")}
                for r in csv.DictReader(f)]


def pedir_datos():
    productos = []
    print("Datos de cada producto (nombre vacío para terminar).\n")
    while True:
        nombre = input("Nombre: ").strip()
        if not nombre:
            break
        detalle = input("Detalle (ej. 1 pieza): ").strip()
        codigo = input("Código: ").strip()
        medida = input("Medida/unidad: ").strip()
        while True:
            precio = input("Precio (ej. 6078.50): ").strip()
            try:
                separar_precio(precio)
                break
            except ValueError:
                print("  Precio no válido.")
        productos.append(dict(nombre=nombre, detalle=detalle, codigo=codigo,
                              medida=medida, precio=precio))
        print()
    return productos


if __name__ == "__main__":
    lista = leer_csv(sys.argv[1]) if len(sys.argv) > 1 else pedir_datos()
    if lista:
        generar(lista)
    else:
        print("No se capturó ningún producto.")
