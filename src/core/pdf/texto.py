"""Medir, partir y escribir texto en una página, con el tamaño que mejor quepa."""
from src.core.pdf.fuentes import NORMAL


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


def rango(mayor, menor, paso=0.5):
    out, v = [], mayor
    while v >= menor - 1e-9:
        out.append(v)
        v -= paso
    return out


def ajuste(f, texto, ancho, fases):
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


def una_linea(f, texto, ancho, tam_max, tam_min):
    rg, tam = ajuste(f, texto, ancho, [(rango(tam_max, tam_min), 1)])
    return (rg[0] if rg else ""), tam
