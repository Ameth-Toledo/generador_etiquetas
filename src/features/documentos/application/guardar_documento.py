import time

from src.features.documentos.domain.registro import MAX_DOCUMENTOS, armar_registro, resumen


class GuardarDocumento:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, id_, datos):
        existente = self.repositorio.obtener(id_)
        if not existente and self.repositorio.total() >= MAX_DOCUMENTOS:
            raise ValueError(f"Llegaste al máximo de {MAX_DOCUMENTOS} documentos. Borra alguno para guardar más.")
        registro = armar_registro(id_, datos, existente, int(time.time()))
        self.repositorio.guardar(id_, registro)
        return resumen(registro)
