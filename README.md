# Generador de etiquetas

Página web para generar etiquetas de precio en PDF a partir de listas de productos. Hecha con Flask y PyMuPDF, con las listas guardadas en Upstash Redis y desplegada en Vercel.

Usa la plantilla de Canva `PRECIOS_ALEXIS.pdf` (logo y lema) y las fuentes Roboto.

## Ejecutar en local

```bash
python -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python main.py
```

Abre http://localhost:5000.

Sin variables de entorno funciona en modo local: no hay login ni nube, y las listas se guardan solo en el navegador.

## Variables de entorno

Se configuran en Vercel (Settings > Environment Variables) o en tu terminal al correr en local. Todas son opcionales.

### Base de datos (Upstash Redis)

La app usa la primera pareja de variables que encuentre, en este orden:

| URL | Token |
|---|---|
| `UPSTASH_REDIS_REST_URL` | `UPSTASH_REDIS_REST_TOKEN` |
| `KV_REST_API_URL` | `KV_REST_API_TOKEN` |
| `STORAGE_REST_API_URL` | `STORAGE_REST_API_TOKEN` |

La integración de Upstash en Vercel las agrega sola, con el prefijo que hayas elegido. Sin ellas la página funciona en modo local.

### Acceso (login)

| Variable | Qué hace |
|---|---|
| `USUARIOS` | Usuarios con login, como una lista en JSON. Cada uno lleva `usuario`, `correo` y `clave` (la contraseña ya convertida en hash, nunca en texto). |
| `APP_PASSWORD` | Una sola contraseña compartida. Solo se usa si no defines `USUARIOS`. |
| `SECRET_KEY` | Texto largo al azar para firmar la sesión. Si no la defines, se calcula a partir de las demás variables. |

Reglas:

- Si defines `USUARIOS` o `APP_PASSWORD`, la página pide login. Si no defines ninguna, queda abierta.
- Si `USUARIOS` existe pero tiene un JSON inválido, nadie puede entrar hasta corregirlo.
- Se acepta el nombre de usuario o el correo, sin importar mayúsculas.
- Tras 8 intentos fallidos desde una misma IP, se bloquea el acceso durante 15 minutos.
- La sesión dura 30 días.
- Borrar un producto del catálogo pide de nuevo la contraseña de quien tiene la sesión abierta.

Ejemplo de `USUARIOS`:

```json
[{"usuario": "ana", "correo": "ana@ejemplo.com", "clave": "v1.<sal>.<hash>"}]
```

Para generar el valor de `clave` a partir de una contraseña:

```bash
venv/bin/python -c "from src.core.security import hacer_clave; print(hacer_clave('tu-contraseña'))"
```

Si cambias `USUARIOS`, `APP_PASSWORD` o las credenciales de Redis sin definir `SECRET_KEY`, las sesiones abiertas dejan de ser válidas y hay que volver a entrar.

### Automática

`VERCEL` la define Vercel. Con ella, la cookie de sesión se marca como segura (solo HTTPS).

## Formatos de PDF

Cada formato tiene orientación horizontal o vertical, y la página recuerda la elegida en cada uno.

- 1, 2, 4, 6 y 8 etiquetas por hoja, a partir de la plantilla de Canva.
- Etiqueta de 8.5 x 11.5 cm, 4 por hoja.
- Tira de 2 cm de alto, del ancho de su información.

## Línea de comandos

```bash
venv/bin/python -m src.features.etiquetas.infrastructure.cli productos.csv
```

Con un CSV de columnas `nombre,detalle,codigo,medida,precio`. Sin el archivo, pide los datos uno por uno. El resultado queda en `etiquetas.pdf`.

## Estructura

```
main.py                     arranca la app y registra las rutas
src/
  core/                     lo compartido: configuración, Redis, seguridad, límite de intentos
    pdf/                    fuentes y texto de los PDF
    assets/                 plantilla de Canva, fuentes y logos
  features/
    auth/                   login y protección de rutas
    listas/                 listas guardadas
    catalogo/               catálogo de productos
    etiquetas/              generación de los PDF
    web/                    página, app instalable y ping
```

Cada feature tiene `application` (casos de uso), `domain` (reglas) e `infrastructure` (controllers, routes y adapters).

## Despliegue en Vercel

`vercel.json` apunta a `main.py`, incluye la carpeta `src` y programa una llamada diaria a `/ping` para que Upstash no archive la base.
