import json
import urllib.error
import urllib.request

from src.core.config import GROQ_API_KEY, GROQ_MODEL
from src.features.chat.domain.errores import ChatNoConfigurado, ErrorModelo
from src.features.chat.domain.modelo_lenguaje import ModeloLenguaje

URL = "https://api.groq.com/openai/v1/chat/completions"
ERRORES = {
    401: "La clave de Groq no es válida.",
    403: "Groq rechazó la petición.",
    429: "Groq está limitando las peticiones. Espera un momento e inténtalo de nuevo.",
    413: "La conversación es demasiado larga para el modelo. Empieza una nueva.",
}


def motivo(e):
    try:
        texto = json.loads(e.read())["error"]["message"]
    except Exception:
        return ""
    return ": " + str(texto)[:300]


ALTERNOS = ("openai/gpt-oss-120b", "llama-3.1-8b-instant", "openai/gpt-oss-20b")
disponible = []


def candidatos():
    lista = disponible + [GROQ_MODEL] + list(ALTERNOS)
    return list(dict.fromkeys(lista))


class GroqModelo(ModeloLenguaje):
    def responder(self, mensajes):
        if not GROQ_API_KEY:
            raise ChatNoConfigurado()
        primero = None
        for modelo in candidatos():
            try:
                texto = self.llamar(modelo, mensajes)
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    primero = primero or ErrorModelo(f"Groq no pudo responder (error 404){motivo(e)}", 502)
                    continue
                if e.code in ERRORES:
                    raise ErrorModelo(ERRORES[e.code], 502)
                raise ErrorModelo(f"Groq no pudo responder (error {e.code}){motivo(e)}", 502)
            except (urllib.error.URLError, TimeoutError, OSError):
                raise ErrorModelo("No se pudo conectar con Groq. Revisa la conexión e inténtalo de nuevo.", 504)
            except (KeyError, IndexError, TypeError, ValueError):
                raise ErrorModelo("Groq respondió algo que no se pudo leer.", 502)
            if modelo not in disponible:
                disponible.insert(0, modelo)
            return texto
        raise primero

    def llamar(self, modelo, mensajes):
        cuerpo = {
            "model": modelo,
            "messages": mensajes,
            "temperature": 0.3,
            "max_tokens": 6000,
            "response_format": {"type": "json_object"},
        }
        peticion = urllib.request.Request(
            URL, data=json.dumps(cuerpo).encode(), method="POST",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json",
                     "User-Agent": "generador-etiquetas/1.0"})
        with urllib.request.urlopen(peticion, timeout=50) as r:
            datos = json.loads(r.read())
        return datos["choices"][0]["message"]["content"] or ""
