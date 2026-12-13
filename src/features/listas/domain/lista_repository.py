from abc import ABC, abstractmethod


class ListaRepository(ABC):
    @abstractmethod
    def listar(self):
        pass

    @abstractmethod
    def guardar(self, id_, lista):
        pass

    @abstractmethod
    def borrar(self, id_):
        pass
