from src.features.chat.application.conversar import Conversar
from src.features.chat.infrastructure.adapters.groq_modelo import GroqModelo
from src.features.documentos.application.generar_documento import GenerarDocumento

conversar = Conversar(GroqModelo(), GenerarDocumento())
