class EliminarCatalogo:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, claves):
        return self.repositorio.eliminar(claves)
