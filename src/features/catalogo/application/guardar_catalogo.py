import json

from src.features.catalogo.domain.producto_catalogo import clave_producto, limpiar_producto


class GuardarCatalogo:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def execute(self, lote):
        """Agrega o actualiza productos (por su clave) en un solo comando. ValueError si alguno no es válido."""
        claves, valores = [], {}
        for p in lote:
            prod = limpiar_producto(p)
            k = clave_producto(prod)
            claves.append(k)
            valores[k] = json.dumps([prod["nombre"], prod["detalle"], prod["codigo"], prod["medida"], prod["precio"]],
                                    ensure_ascii=False, separators=(",", ":"))
        self.repositorio.guardar(valores)
        return claves
