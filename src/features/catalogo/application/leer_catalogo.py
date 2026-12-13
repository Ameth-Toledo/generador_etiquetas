import json

PRESUPUESTO_PAGINA = 900_000


class LeerCatalogo:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, cursor):
        """Una página del catálogo (de ~1 MB como máximo). Devuelve (filas, cursor siguiente, total)."""
        filas, usados, total = [], 0, None
        if cursor == "0":
            total = self.repositorio.total()
        for _ in range(12):
            cursor, plano = self.repositorio.escanear(cursor)
            for k, v in zip(plano[0::2], plano[1::2]):
                try:
                    nombre, detalle, codigo, medida, precio = json.loads(v)
                except (ValueError, TypeError):
                    continue
                filas.append([k, nombre, detalle, codigo, medida, precio])
                usados += len(k) + len(v)
            if str(cursor) == "0" or usados >= PRESUPUESTO_PAGINA:
                break
        return filas, str(cursor), total
