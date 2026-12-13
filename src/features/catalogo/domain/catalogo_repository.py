from abc import ABC, abstractmethod


class CatalogoRepository(ABC):
    @abstractmethod
    def total(self):
        """Cuántos productos hay."""

    @abstractmethod
    def escanear(self, cursor):
        """Una vuelta del recorrido: (cursor siguiente, lista plana clave, valor, clave, valor...)."""

    @abstractmethod
    def guardar(self, valores):
        """Agrega o actualiza {clave: json}."""

    @abstractmethod
    def eliminar(self, claves):
        """Borra por clave y devuelve cuántos se borraron."""
