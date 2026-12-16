from src.features.documentos.application.borrar_documento import BorrarDocumento
from src.features.documentos.application.generar_documento import GenerarDocumento
from src.features.documentos.application.guardar_documento import GuardarDocumento
from src.features.documentos.application.leer_documento import LeerDocumento
from src.features.documentos.application.listar_documentos import ListarDocumentos
from src.features.documentos.infrastructure.adapters.redis_documento_repository import RedisDocumentoRepository

repositorio = RedisDocumentoRepository()
listar_documentos = ListarDocumentos(repositorio)
leer_documento = LeerDocumento(repositorio)
guardar_documento = GuardarDocumento(repositorio)
borrar_documento = BorrarDocumento(repositorio)
generar_documento = GenerarDocumento()
