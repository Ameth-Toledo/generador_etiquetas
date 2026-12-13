from src.features.listas.application.borrar_lista import BorrarLista
from src.features.listas.application.guardar_lista import GuardarLista
from src.features.listas.application.listar_listas import ListarListas
from src.features.listas.infrastructure.adapters.redis_lista_repository import RedisListaRepository

repositorio = RedisListaRepository()
listar_listas = ListarListas(repositorio)
guardar_lista = GuardarLista(repositorio)
borrar_lista = BorrarLista(repositorio)
