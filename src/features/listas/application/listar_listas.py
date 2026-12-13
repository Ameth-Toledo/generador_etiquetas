class ListarListas:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self):
        return self.repositorio.listar()
