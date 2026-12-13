from abc import ABC, abstractmethod


class ListaRepository(ABC):
    @abstractmethod
    def listar(self):
        """Todas las listas guardadas (diccionarios)."""

    @abstractmethod
    def guardar(self, id_, lista):
        """Crea o reemplaza la lista."""

    @abstractmethod
    def borrar(self, id_):
        """Quita la lista."""
