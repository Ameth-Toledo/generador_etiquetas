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

### Asistente de documentos (Groq)

| Variable | Qué hace |
|---|---|
| `GROQ_API_KEY` | Clave de la API de Groq. Sin ella, el asistente responde que no está configurado y el resto de la página funciona igual. |
| `GROQ_MODEL` | Modelo a usar. Opcional; por defecto `llama-3.3-70b-versatile`. |

La clave solo la lee el servidor y nunca se envía al navegador. Para probarlo en local:

```bash
GROQ_API_KEY=tu-clave venv/bin/python main.py
```

En Vercel se agrega en Settings, Environment Variables, y hay que volver a desplegar.

### Automática

`VERCEL` la define Vercel. Con ella, la cookie de sesión se marca como segura (solo HTTPS).

## Formatos de PDF

Cada formato tiene orientación horizontal o vertical, y la página recuerda la elegida en cada uno.

- 1, 2, 4, 6 y 8 etiquetas por hoja, a partir de la plantilla de Canva.
- Etiqueta de 8.5 x 11.5 cm, 4 por hoja.
- Tira de 2 cm de alto, del ancho de su información.

## Asistente

El botón Asistente de la barra lateral abre una vista aparte (`/asistente`) con un chat que genera documentos y edita productos. El sidebar con las listas sigue a la izquierda, y al elegir una lista, el catálogo o importar se vuelve al editor.

Documentos: si no se indica el formato, entrega un PDF; también puede entregar Excel (.xlsx), Word (.docx) y PowerPoint (.pptx). El modelo nunca devuelve código ni archivos: responde solo un JSON con el título y las secciones (subtítulos, texto, listas y tablas), y el servidor lo valida y lo convierte al archivo con su propio diseño. Todos los archivos usan la tipografía Poppins (licencia OFL, en `src/core/assets`). El PDF la lleva incrustada; en Excel, Word y PowerPoint el archivo pide la fuente por nombre, así que se ve con Poppins solo si está instalada en la computadora que lo abre. Los textos que empiezan con `=`, `+`, `-` o `@` se guardan como texto en Excel, no como fórmulas.

Mis documentos: cada documento que genera el asistente se guarda (solo su contenido: título, secciones y tablas, no el archivo) en Redis, o en el navegador si no hay nube. En el botón Mis documentos se pueden abrir, renombrar y borrar. Al abrir uno, el chat lo carga para corregirlo ("agrega una fila con...", "pásalo a Excel") y lo guarda sobre el mismo documento; una conversación nueva crea otro. Cada documento se ve antes de descargarlo: la vista previa aparece sola en el chat al generarlo o abrirlo (botón Ampliar para verla en grande, y Ver en Mis documentos); es una vista aproximada que se arma en el navegador y descargar otra vez en PDF, Excel, Word o PowerPoint. El asistente devuelve el documento completo en cada cambio, así que documentos muy largos (cientos de filas) pueden no caber en una respuesta del modelo.

Edición de productos: por ejemplo, "edita el producto 0035489 y ponle el precio de 1300.90". El modelo solo propone el cambio (código o nombre, y los campos nuevos); la página busca el producto en las listas (y en el catálogo si no está en ninguna), muestra el antes y el después, y solo lo aplica cuando se pulsa Aplicar cambio. Se cambia en todas las listas donde aparezca el código, se marca como editado y se actualiza el catálogo. En modo local se guarda solo en el navegador. Solo se pueden cambiar nombre, detalle, código, medida y precio, con valores exactos (no relativos); no borra productos.

Límites: hasta 300 documentos guardados de 400 KB cada uno, 40 descargas cada 10 minutos por IP, 80 secciones, 100 elementos por lista, 12 columnas y 500 filas por tabla, 10 cambios por mensaje, y 20 mensajes cada 10 minutos por IP (el contador usa Redis; sin Redis no se aplica). El archivo se entrega en la misma respuesta del chat, porque Vercel no guarda archivos.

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
    icons/                  iconos de PDF, Excel, Word y PowerPoint (se sirven en /icons)
  features/
    auth/                   login y protección de rutas
    listas/                 listas guardadas
    catalogo/               catálogo de productos
    etiquetas/              generación de los PDF
    documentos/             PDF, Excel, Word y PowerPoint a partir de un JSON
    chat/                   asistente con Groq que entrega esos documentos
    web/                    página, app instalable y ping
```

Cada feature tiene `application` (casos de uso), `domain` (reglas) e `infrastructure` (controllers, routes y adapters).

## Despliegue en Vercel

`vercel.json` apunta a `main.py`, incluye la carpeta `src` y programa una llamada diaria a `/ping` para que Upstash no archive la base.
