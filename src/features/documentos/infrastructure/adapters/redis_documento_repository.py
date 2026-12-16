import json

from src.core.redis_client import redis
from src.features.documentos.domain.documento_repository import DocumentoRepository

HASH_DOCUMENTOS = "etiquetas:documentos"


def _leer(valor):
    try:
        registro = json.loads(valor)
    except (ValueError, TypeError):
        return None
    return registro if isinstance(registro, dict) else None


class RedisDocumentoRepository(DocumentoRepository):
    def listar(self):
        res = redis("HGETALL", HASH_DOCUMENTOS)
        pares = res.items() if isinstance(res, dict) else zip(res[0::2], res[1::2])
        return [r for r in (_leer(valor) for _, valor in pares) if r]

    def obtener(self, id_):
        valor = redis("HGET", HASH_DOCUMENTOS, id_)
        return _leer(valor) if valor else None

    def guardar(self, id_, registro):
        redis("HSET", HASH_DOCUMENTOS, id_, json.dumps(registro, ensure_ascii=False))

    def borrar(self, id_):
        redis("HDEL", HASH_DOCUMENTOS, id_)

    def total(self):
        return redis("HLEN", HASH_DOCUMENTOS)
