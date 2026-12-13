"""Línea de comandos.

Usar:   python -m src.features.etiquetas.infrastructure.cli                  -> te pide los datos
        python -m src.features.etiquetas.infrastructure.cli productos.csv    -> lee un CSV
        (columnas: nombre,detalle,codigo,medida,precio)
Deja el resultado en etiquetas.pdf, en la carpeta del proyecto.
"""
import csv
import sys

from src.core.config import SALIDA
from src.core.producto import separar_precio
from src.features.etiquetas.application.construir_pdf import construir_pdf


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
