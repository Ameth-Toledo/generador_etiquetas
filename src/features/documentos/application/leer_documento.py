class LeerDocumento:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, id_):
        return self.repositorio.obtener(id_)
