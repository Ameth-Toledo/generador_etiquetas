class BorrarDocumento:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, id_):
        self.repositorio.borrar(id_)
