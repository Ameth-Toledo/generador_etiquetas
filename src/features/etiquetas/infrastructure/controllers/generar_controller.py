"""POST /generar?plantilla=...  Devuelve el PDF de las etiquetas."""
import io

from flask import jsonify, request, send_file

from src.core.producto import CAMPOS, separar_precio
from src.features.etiquetas.application.construir_pdf import FORMATOS_PROPIOS, construir_pdf


def generar():
    datos = request.get_json(silent=True)
    if not isinstance(datos, list) or not datos:
        return jsonify(error="No hay productos."), 400
    limpios = []
    try:
        for p in datos:
            prod = {k: str(p.get(k, "")).strip() for k in CAMPOS}
            separar_precio(prod["precio"])
            limpios.append(prod)
        plantilla = request.args.get("plantilla")
        if plantilla in FORMATOS_PROPIOS:
            pdf = construir_pdf(limpios, plantilla)
        else:
            por_hoja = int(plantilla) if plantilla in ("1", "4", "6", "8") else 2
            pdf = construir_pdf(limpios, por_hoja)
    except ValueError:
        return jsonify(error="Hay un precio que no es válido."), 400
    return send_file(io.BytesIO(pdf), mimetype="application/pdf",
                     download_name="etiquetas.pdf")
