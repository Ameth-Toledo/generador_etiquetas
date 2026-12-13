"""Caso de uso: comprueba usuario y contraseña. Devuelve el nombre de quien entra, o None."""
import hmac

from src.core.config import PASSWORD
from src.core.security import CLAVE_FALSA, USUARIOS, clave_ok


def iniciar_sesion(usuario, clave):
    nombre = None
    if USUARIOS:
        ident = usuario.strip().lower()
        u = next((x for x in USUARIOS if ident and ident in (x["usuario"].lower(), x["correo"].lower())), None)
        if clave_ok(clave, u["clave"] if u else CLAVE_FALSA) and u:
            nombre = u["usuario"]
    elif PASSWORD and hmac.compare_digest(clave.encode(), PASSWORD.encode()):
        nombre = "Usuario"
    return nombre
