class ChatNoConfigurado(Exception):
    pass


class ErrorModelo(Exception):
    def __init__(self, mensaje, estado=502):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.estado = estado
