"""Pantalla de entrada."""
from src.core.security import USUARIOS

LOGIN = """<!doctype html><html lang="es" data-tema="claro"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Entrar</title>
<link rel="icon" type="image/png" href="/logo-etiquetas.png">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#191919;color:#f1f1f1;font-family:'Poppins',sans-serif;color-scheme:dark}
form{background:#222;border:1px solid #383838;border-radius:14px;padding:26px;width:min(92vw,340px)}
img{display:block;width:56px;height:56px;object-fit:contain;margin:0 0 12px}
h1{font-size:20px;margin:0 0 4px;font-weight:600}
.by{font-size:12px;color:#a3a3a3;margin:0 0 8px}
.by a{color:#4f7cff;text-decoration:none}
.by a:hover{text-decoration:underline}
label{display:block;font-size:13px;color:#a3a3a3;margin:12px 0 5px}
input{width:100%;padding:11px 12px;font-size:15px;font-family:inherit;color:#f1f1f1;background:#1d1d1d;border:1px solid #383838;border-radius:10px;box-sizing:border-box}
input:focus{outline:2px solid #4f7cff}
button{margin-top:16px;width:100%;padding:11px;font-size:15px;font-family:inherit;font-weight:600;color:#fff;background:#4f7cff;border:0;border-radius:10px;cursor:pointer}
p{color:#ff6b6b;font-size:13px;margin:12px 0 0}
html[data-tema=claro] body{background:#f4f5f7;color:#1c1f26;color-scheme:light}
html[data-tema=claro] form{background:#fff;border-color:#d5d9e0}
html[data-tema=claro] input{background:#fff;color:#1c1f26;border-color:#d5d9e0}
html[data-tema=claro] label,html[data-tema=claro] .by{color:#5f6673}
</style><script>try{if(localStorage.getItem("etiquetas_tema")==="oscuro")document.documentElement.dataset.tema=""}catch(e){}</script></head><body><form method="post">
<img src="/logo-etiquetas.png" alt="" onerror="this.remove()">
<h1>Generador de etiquetas</h1>
<div class="by">by <a href="https://www.amethdev.com/" target="_blank" rel="noopener noreferrer">Ameth Toledo</a></div>
__USUARIO__
<label for="clave">Contraseña</label>
<input type="password" id="clave" name="clave" autocomplete="current-password" required>
<button>Entrar</button>__ERROR__</form></body></html>"""

CAMPO_USUARIO = """<label for="usuario">Correo o usuario</label>
<input type="text" id="usuario" name="usuario" autocomplete="username" autocapitalize="none" autofocus required>"""


def pagina_login(error=""):
    html = LOGIN.replace("__USUARIO__", CAMPO_USUARIO if USUARIOS else "")
    return html.replace("__ERROR__", f"<p>{error}</p>" if error else "")
