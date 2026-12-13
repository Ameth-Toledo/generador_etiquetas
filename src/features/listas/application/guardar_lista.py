from src.features.listas.domain.lista import limpiar_lista


class GuardarLista:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, id_, datos):
        lista = limpiar_lista(datos, id_)
        self.repositorio.guardar(id_, lista)
