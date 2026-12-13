from src.features.catalogo.application.eliminar_catalogo import EliminarCatalogo
from src.features.catalogo.application.guardar_catalogo import GuardarCatalogo
from src.features.catalogo.application.leer_catalogo import LeerCatalogo
from src.features.catalogo.infrastructure.adapters.redis_catalogo_repository import RedisCatalogoRepository

repositorio = RedisCatalogoRepository()
leer_catalogo = LeerCatalogo(repositorio)
guardar_catalogo = GuardarCatalogo(repositorio)
eliminar_catalogo = EliminarCatalogo(repositorio)
