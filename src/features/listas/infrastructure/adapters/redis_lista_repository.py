import json

from src.core.redis_client import redis
from src.features.listas.domain.lista_repository import ListaRepository

HASH_LISTAS = "etiquetas:listas"


class RedisListaRepository(ListaRepository):
    def listar(self):
        res = redis("HGETALL", HASH_LISTAS)
        pares = res.items() if isinstance(res, dict) else zip(res[0::2], res[1::2])
        listas = []
        for _, valor in pares:
            try:
                lista = json.loads(valor)
            except (ValueError, TypeError):
                continue
            if isinstance(lista, dict):
                listas.append(lista)
        return listas

    def guardar(self, id_, lista):
        redis("HSET", HASH_LISTAS, id_, json.dumps(lista, ensure_ascii=False))

    def borrar(self, id_):
        redis("HDEL", HASH_LISTAS, id_)
