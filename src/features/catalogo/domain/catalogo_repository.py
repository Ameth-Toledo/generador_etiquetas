from abc import ABC, abstractmethod


class CatalogoRepository(ABC):
    @abstractmethod
    def total(self):
        pass

    @abstractmethod
    def escanear(self, cursor):
        pass

    @abstractmethod
    def guardar(self, valores):
        pass

    @abstractmethod
    def eliminar(self, claves):
        pass
