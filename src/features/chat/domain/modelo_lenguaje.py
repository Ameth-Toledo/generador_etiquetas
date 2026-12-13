from abc import ABC, abstractmethod


class ModeloLenguaje(ABC):
    @abstractmethod
    def responder(self, mensajes):
        pass
