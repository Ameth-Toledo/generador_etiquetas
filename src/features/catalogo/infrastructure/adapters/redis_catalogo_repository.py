from src.core.redis_client import redis
from src.features.catalogo.domain.catalogo_repository import CatalogoRepository

HASH_CATALOGO = "etiquetas:catalogo"


class RedisCatalogoRepository(CatalogoRepository):
    def total(self):
        return redis("HLEN", HASH_CATALOGO)

    def escanear(self, cursor):
        return redis("HSCAN", HASH_CATALOGO, cursor, "COUNT", 3000)

    def guardar(self, valores):
        comando = ["HSET", HASH_CATALOGO]
        for k, v in valores.items():
            comando += [k, v]
        redis(*comando)

    def eliminar(self, claves):
        return redis("HDEL", HASH_CATALOGO, *claves)
