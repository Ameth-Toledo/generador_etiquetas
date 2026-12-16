from src.features.documentos.domain.registro import resumen


class ListarDocumentos:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self):
        lista = [resumen(r) for r in self.repositorio.listar()]
        return sorted(lista, key=lambda r: r.get("actualizado") or 0, reverse=True)
