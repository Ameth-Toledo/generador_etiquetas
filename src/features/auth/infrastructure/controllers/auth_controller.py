"""Entrar, salir y proteger las rutas con la sesión."""
from flask import jsonify, redirect, request, session

from src.core.rate_limit import bloqueado, limpiar_fallos, registrar_fallo
from src.core.security import AUTH
from src.features.auth.application.iniciar_sesion import iniciar_sesion
from src.features.auth.infrastructure.pages.login_page import pagina_login

PUBLICAS = ("/login", "/ping", "/logo-etiquetas.png", "/manifest.webmanifest", "/sw.js",
            "/icono-192.png", "/icono-512.png")


def proteger():
    if not AUTH or request.path in PUBLICAS or session.get("ok"):
        return None
    if request.path.startswith("/api/") or request.path == "/generar":
        return jsonify(error="No autorizado"), 401
    return redirect("/login")


def login():
    if not AUTH:
        return redirect("/")
    if request.method == "GET":
        return pagina_login()
    if bloqueado():
        return pagina_login("Demasiados intentos. Espera 15 minutos."), 429
    nombre = iniciar_sesion(request.form.get("usuario", ""), request.form.get("clave", ""))
    if not nombre:
        registrar_fallo()
        return pagina_login("Usuario o contraseña incorrectos."), 401
    limpiar_fallos()
    session.clear()
    session.permanent = True
    session["ok"] = True
    session["usuario"] = nombre
    return redirect("/")


def salir():
    session.clear()
    return redirect("/login" if AUTH else "/")


def api_yo():
    return jsonify(auth=AUTH, usuario=session.get("usuario"))
