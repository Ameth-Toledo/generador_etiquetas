from src.features.documentos.domain.documento import MIMETYPES, nombre_archivo, validar_documento
from src.features.documentos.infrastructure.renderers import docx, pdf, pptx, xlsx

RENDERERS = {"pdf": pdf.renderizar, "xlsx": xlsx.renderizar, "docx": docx.renderizar, "pptx": pptx.renderizar}


class GenerarDocumento:
    def execute(self, datos):
        doc = validar_documento(datos)
        contenido = RENDERERS[doc["formato"]](doc)
        return {
            "nombre": nombre_archivo(doc["titulo"], doc["formato"]),
            "mimetype": MIMETYPES[doc["formato"]],
            "contenido": contenido,
            "documento": doc,
        }
