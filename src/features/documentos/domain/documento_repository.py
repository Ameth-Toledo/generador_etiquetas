from abc import ABC, abstractmethod


class DocumentoRepository(ABC):
    @abstractmethod
    def listar(self):
        pass

    @abstractmethod
    def obtener(self, id_):
        pass

    @abstractmethod
    def guardar(self, id_, registro):
        pass

    @abstractmethod
    def borrar(self, id_):
        pass

    @abstractmethod
    def total(self):
        pass
