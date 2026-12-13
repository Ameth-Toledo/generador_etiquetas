import json

from src.features.chat.domain.mensajes import preparar_historial
from src.features.chat.domain.prompt import SISTEMA


class Conversar:
    def __init__(self, modelo, generar_documento):
        self.modelo = modelo
        self.generar_documento = generar_documento

    def execute(self, mensajes):
        historial = preparar_historial(mensajes)
        crudo = self.modelo.responder([{"role": "system", "content": SISTEMA}] + historial)
        try:
            datos = json.loads(crudo)
        except ValueError:
            datos = None
        if not isinstance(datos, dict):
            return {"respuesta": str(crudo).strip()[:4000] or "No pude responder, inténtalo de nuevo.", "archivo": None}
        respuesta = str(datos.get("respuesta") or "").strip()[:4000]
        archivo = None
        if datos.get("documento"):
            try:
                archivo = self.generar_documento.execute(datos["documento"])
            except Exception:
                respuesta = (respuesta + "\n\n" if respuesta else "") + \
                    "No pude armar el archivo con esos datos. Pídelo de nuevo con un poco más de detalle."
        if not respuesta:
            respuesta = "Listo, aquí tienes el archivo." if archivo else "No te entendí, ¿puedes decirlo de otra forma?"
        return {"respuesta": respuesta, "archivo": archivo}
