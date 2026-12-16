(() => {
  const $ = id => document.getElementById(id);
  const CAMPOS_EDITABLES = ["nombre", "detalle", "codigo", "medida", "precio"];
  const ROTULOS = {nombre: "Nombre", detalle: "Detalle", codigo: "Código", medida: "Medida", precio: "Precio"};
  const chat = {historial: [], ocupado: false, docId: null};
  const LOCAL_DOCS = "etiquetas_documentos";
  const FORMATOS = [["pdf", "PDF"], ["xlsx", "Excel"], ["docx", "Word"], ["pptx", "PowerPoint"]];
  const CARPETA = '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>';
  const AMPLIAR = '<path d="M15 3h6v6"/><path d="m21 3-7 7"/><path d="m3 21 7-7"/><path d="M9 21H3v-6"/>';
  const ICONOS_FORMATO = {pdf: "pdf", xlsx: "excel", docx: "word", pptx: "powerpoint"};
  const ATRAS = '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>';
  const trazosDescarga = '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>';

  const norm = s => String(s == null ? "" : s).split(/\s+/).filter(Boolean).join(" ").toUpperCase();

  function llave(p) {
    const c = norm(p.codigo);
    return c || "N:" + [p.nombre, p.detalle, p.medida].map(norm).join("|");
  }

  function valorVisible(campo, v) {
    if (campo !== "precio") return v === "" || v == null ? "(vacío)" : String(v);
    return formatoPrecio(v);
  }

  function abrirChat(empujar) {
    document.body.classList.add("en-chat");
    $("btnChat").classList.add("activa-vista");
    if (empujar && location.pathname !== "/asistente") history.pushState(null, "", "/asistente");
    document.title = "Asistente - Generador de etiquetas";
    $("chatTexto").focus();
  }

  function cerrarChat(empujar) {
    document.body.classList.remove("en-chat");
    $("btnChat").classList.remove("activa-vista");
    if (empujar && location.pathname !== "/") history.pushState(null, "", "/");
    document.title = "Generador de etiquetas by Ameth Toledo";
  }

  function agregarAlChat(el) {
    const m = $("chatMensajes");
    m.appendChild(el);
    m.scrollTop = m.scrollHeight;
    return el;
  }

  function burbuja(clase, texto) {
    const b = document.createElement("div");
    b.className = "burbuja " + clase;
    b.textContent = texto;
    return agregarAlChat(b);
  }

  function descargarBase64(archivo) {
    const bin = atob(archivo.datos);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const url = URL.createObjectURL(new Blob([bytes], {type: archivo.mimetype}));
    const a = document.createElement("a");
    a.href = url;
    a.download = archivo.nombre;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }

  function botonArchivo(b, archivo) {
    const btn = document.createElement("button");
    btn.className = "archivo";
    const extension = archivo.nombre.split(".").pop().toLowerCase();
    if (ICONOS_FORMATO[extension]) btn.appendChild(iconoFormato(extension, 20));
    else btn.innerHTML = icono(trazosDescarga);
    btn.appendChild(document.createTextNode(archivo.nombre));
    btn.onclick = () => descargarBase64(archivo);
    b.appendChild(btn);
  }

  async function guardarLista(l) {
    if (!nube) { guardarLocal(); return; }
    const r = await fetch("/api/listas/" + l.id, {method: "PUT", headers: JSON_H, body: JSON.stringify(l)});
    if (r.status === 401) { location.href = "/login"; throw new Error("auth"); }
    if (!r.ok) throw new Error("No se pudo guardar la lista " + titulo(l) + ".");
  }

  function coincideAccion(a, p) {
    if (a.codigo) return norm(p.codigo) === norm(a.codigo);
    const texto = norm([p.codigo, p.nombre, p.detalle, p.medida].join(" "));
    return norm(a.buscar).split(" ").every(w => texto.includes(w));
  }

  async function buscarCatalogo(a) {
    if (catalogo.cargado) return [...catalogo.mapa.values()].filter(p => coincideAccion(a, p));
    const res = [];
    let cursor = "0";
    do {
      const r = await fetch("/api/catalogo?cursor=" + cursor);
      if (r.status === 401) { location.href = "/login"; throw new Error("auth"); }
      if (!r.ok) throw new Error("No pude consultar el catálogo.");
      const d = await r.json();
      for (const [, nombre, detalle, codigo, medida, precio] of d.productos) {
        const p = {nombre, detalle, codigo, medida, precio};
        if (coincideAccion(a, p)) res.push(p);
      }
      cursor = d.cursor;
      if (a.codigo && res.length) break;
    } while (cursor !== "0");
    return res;
  }

  async function localizar(a) {
    const grupos = new Map();
    const orden = [...db.listas].sort((x, y) => (y.creada || 0) - (x.creada || 0));
    for (const l of orden) {
      l.productos.forEach((p, idx) => {
        if (!coincideAccion(a, p)) return;
        const k = llave(p);
        if (!grupos.has(k)) grupos.set(k, []);
        grupos.get(k).push({lista: l, idx, producto: p});
      });
    }
    if (grupos.size === 1) {
      const ocurrencias = [...grupos.values()][0];
      return {estado: "ok", ocurrencias, base: ocurrencias[0].producto};
    }
    if (grupos.size > 1) return {estado: "varios", candidatos: [...grupos.values()].map(g => g[0].producto)};
    if (!nube) return {estado: "nada"};
    const enCatalogo = await buscarCatalogo(a);
    if (enCatalogo.length === 1) return {estado: "ok", ocurrencias: [], base: enCatalogo[0]};
    if (enCatalogo.length > 1) return {estado: "varios", candidatos: enCatalogo};
    return {estado: "nada"};
  }

  function cambiosReales(base, cambios) {
    return CAMPOS_EDITABLES.filter(c => c in cambios && String(base[c] == null ? "" : base[c]) !== cambios[c]);
  }

  function descripcion(a) { return a.codigo ? "el código " + a.codigo : "«" + a.buscar + "»"; }

  function linea(texto, clase) {
    const d = document.createElement("div");
    d.className = clase || "";
    d.textContent = texto;
    return d;
  }

  function tarjeta(item) {
    const caja = document.createElement("div");
    caja.className = "cambio";
    const { accion: a, loc } = item;
    if (loc.estado === "nada") {
      caja.appendChild(linea(`No encontré ningún producto con ${descripcion(a)}.`, "cambio-aviso"));
      return caja;
    }
    if (loc.estado === "varios") {
      caja.appendChild(linea(`Encontré varios productos con ${descripcion(a)}. Dime el código de cuál:`, "cambio-aviso"));
      loc.candidatos.slice(0, 6).forEach(p => caja.appendChild(linea(`${p.codigo || "sin código"} - ${p.nombre}`, "cambio-opcion")));
      if (loc.candidatos.length > 6) caja.appendChild(linea(`y ${loc.candidatos.length - 6} más.`, "cambio-opcion"));
      return caja;
    }
    const reales = cambiosReales(loc.base, a.cambios);
    caja.appendChild(linea(`${loc.base.nombre}${loc.base.codigo ? " (" + loc.base.codigo + ")" : ""}`, "cambio-titulo"));
    if (!reales.length) {
      caja.appendChild(linea("Ya tiene esos valores, no hay nada que cambiar.", "cambio-aviso"));
      return caja;
    }
    reales.forEach(c => caja.appendChild(linea(`${ROTULOS[c]}: ${valorVisible(c, loc.base[c])} → ${valorVisible(c, a.cambios[c])}`, "cambio-fila")));
    const nombres = [...new Set(loc.ocurrencias.map(o => titulo(o.lista)))];
    const donde = [];
    if (nombres.length) donde.push(`${nombres.length} ${nombres.length === 1 ? "lista" : "listas"} (${nombres.slice(0, 4).join(", ")}${nombres.length > 4 ? "..." : ""})`);
    if (nube) donde.push("el catálogo");
    caja.appendChild(linea("Se cambia en: " + (donde.join(" y ") || "este navegador"), "cambio-donde"));
    if (!nube) caja.appendChild(linea("Modo local: el cambio se guarda solo en este navegador.", "cambio-donde"));
    item.aplicable = true;
    return caja;
  }

  async function aplicarAccion(a) {
    const loc = await localizar(a);
    if (loc.estado !== "ok") return `No encontré ${descripcion(a)}.`;
    if (!cambiosReales(loc.base, a.cambios).length) return `${loc.base.nombre}: ya tenía esos valores.`;
    const tocadas = new Map();
    let combinado = {...loc.base, ...a.cambios};
    loc.ocurrencias.forEach((o, i) => {
      const nuevo = {...o.producto, ...a.cambios};
      if (cambiosReales(o.producto, a.cambios).length) nuevo.editado = true;
      if (seleccion.delete(o.producto)) seleccion.add(nuevo);
      o.lista.productos[o.idx] = nuevo;
      tocadas.set(o.lista.id, o.lista);
      if (i === 0) combinado = nuevo;
    });
    pintar();
    for (const l of tocadas.values()) await guardarLista(l);
    let partes = tocadas.size ? `${tocadas.size} ${tocadas.size === 1 ? "lista" : "listas"}` : "";
    if (nube) {
      if (!(await catalogar([combinado]))) return `${loc.base.nombre}: se actualizó en ${partes || "ninguna lista"}, pero no se pudo guardar en el catálogo.`;
      partes += (partes ? " y " : "") + "el catálogo";
    }
    return `${loc.base.nombre}${loc.base.codigo ? " (" + loc.base.codigo + ")" : ""}: actualizado en ${partes || "este navegador"}.`;
  }

  async function revisarCambios(b, acciones) {
    const caja = document.createElement("div");
    caja.className = "cambios";
    caja.appendChild(linea("Buscando el producto...", "cambio-aviso"));
    b.appendChild(caja);
    try {
      const items = [];
      for (const a of acciones) items.push({accion: a, loc: await localizar(a), aplicable: false});
      caja.textContent = "";
      items.forEach(it => caja.appendChild(tarjeta(it)));
      const aplicables = items.filter(it => it.aplicable);
      if (!aplicables.length) return;
      const fila = document.createElement("div");
      fila.className = "cambio-botones";
      const ok = document.createElement("button");
      ok.className = "primary";
      ok.textContent = aplicables.length > 1 ? `Aplicar ${aplicables.length} cambios` : "Aplicar cambio";
      const no = document.createElement("button");
      no.textContent = "Descartar";
      fila.append(ok, no);
      caja.appendChild(fila);
      no.onclick = () => { caja.textContent = ""; caja.appendChild(linea("Cambio descartado.", "cambio-aviso")); };
      ok.onclick = async () => {
        ok.disabled = no.disabled = true;
        caja.textContent = "";
        caja.appendChild(linea("Aplicando...", "cambio-aviso"));
        try {
          const resultados = [];
          for (const it of aplicables) resultados.push(await aplicarAccion(it.accion));
          caja.textContent = "";
          resultados.forEach(t => caja.appendChild(linea(t, "cambio-hecho")));
        } catch (e) {
          caja.textContent = "";
          caja.appendChild(linea(e.message === "auth" ? "Tu sesión venció." : (e.message || "No se pudo aplicar el cambio."), "cambio-aviso error"));
        }
        $("chatMensajes").scrollTop = $("chatMensajes").scrollHeight;
      };
    } catch (e) {
      if (e.message === "auth") return;
      caja.textContent = "";
      caja.appendChild(linea(e.message || "No pude revisar los productos.", "cambio-aviso error"));
    }
    $("chatMensajes").scrollTop = $("chatMensajes").scrollHeight;
  }

  function docsLocal() {
    try {
      const d = JSON.parse(localStorage.getItem(LOCAL_DOCS));
      return d && typeof d === "object" ? d : {};
    } catch (e) { return {}; }
  }

  async function api(url, opciones) {
    const r = await fetch(url, opciones);
    if (r.status === 401) { location.href = "/login"; throw new Error("auth"); }
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || "No se pudo completar la solicitud.");
    return j;
  }

  const docs = {
    async listar() {
      if (nube) return api("/api/documentos");
      return Object.values(docsLocal()).map(({documento, ...resumen}) => resumen).sort((a, b) => b.actualizado - a.actualizado);
    },
    async leer(id) {
      if (nube) return api("/api/documentos/" + id);
      const r = docsLocal()[id];
      if (!r) throw new Error("No encontré ese documento.");
      return r;
    },
    async guardar(id, documento) {
      if (nube) return api("/api/documentos/" + id, {method: "PUT", headers: JSON_H, body: JSON.stringify({documento})});
      const todos = docsLocal();
      const ahora = Math.floor(Date.now() / 1000);
      todos[id] = {id, titulo: documento.titulo, formato: documento.formato, creado: todos[id] ? todos[id].creado : ahora, actualizado: ahora, documento};
      try { localStorage.setItem(LOCAL_DOCS, JSON.stringify(todos)); }
      catch (e) { throw new Error("Este navegador no tiene espacio para guardar el documento."); }
      return todos[id];
    },
    async borrar(id) {
      if (nube) { await api("/api/documentos/" + id, {method: "DELETE"}); return; }
      const todos = docsLocal();
      delete todos[id];
      localStorage.setItem(LOCAL_DOCS, JSON.stringify(todos));
    },
  };

  function avisoChat(texto) {
    $("chatEstado").textContent = texto;
    $("chatEstado").className = texto ? "msg error" : "msg";
  }

  function iconoFormato(formato, tam) {
    const i = document.createElement("img");
    i.src = "/icons/" + ICONOS_FORMATO[formato] + ".svg";
    i.alt = "";
    i.width = i.height = tam;
    i.className = "ico-formato";
    return i;
  }

  function elemento(etiqueta, texto, padre) {
    const e = document.createElement(etiqueta);
    if (texto != null) e.textContent = texto;
    if (padre) padre.appendChild(e);
    return e;
  }

  function pintarPrevia(doc, hoja) {
    hoja.textContent = "";
    elemento("h1", doc.titulo, hoja);
    for (const s of doc.secciones) {
      if (s.tipo === "subtitulo") elemento("h2", s.texto, hoja);
      else if (s.tipo === "texto") s.texto.split("\n").filter(l => l.trim()).forEach(l => elemento("p", l, hoja));
      else if (s.tipo === "lista") {
        const ul = elemento("ul", null, hoja);
        s.items.forEach(i => elemento("li", i, ul));
      } else if (s.tipo === "tabla") {
        const caja = elemento("div", null, hoja);
        caja.className = "tabla-previa";
        const tabla = elemento("table", null, caja);
        const cab = elemento("tr", null, elemento("thead", null, tabla));
        s.columnas.forEach(c => elemento("th", c, cab));
        const cuerpo = elemento("tbody", null, tabla);
        s.filas.forEach(f => {
          const tr = elemento("tr", null, cuerpo);
          s.columnas.forEach((_, i) => elemento("td", f[i] || "", tr));
        });
      }
    }
  }

  function abrirPrevia(doc) {
    pintarPrevia(doc, $("previaHoja"));
    $("previaTitulo").textContent = "Vista previa: " + doc.titulo;
    $("previa").hidden = false;
    $("previaCuerpo").scrollTop = 0;
    $("previaCerrar").focus();
  }

  function cerrarPrevia() { $("previa").hidden = true; }

  function previaEnLinea(b, doc) {
    b.classList.add("ancha");
    const caja = elemento("div", null, b);
    caja.className = "previa-linea";
    const hoja = elemento("article", null, caja);
    hoja.className = "hoja";
    pintarPrevia(doc, hoja);
  }

  function botonesFormato(b, doc) {
    const fila = document.createElement("div");
    fila.className = "formatos";
    const ver = elemento("button", null, fila);
    ver.innerHTML = icono(AMPLIAR) + "Ampliar";
    ver.onclick = () => abrirPrevia(doc);
    fila.appendChild(document.createTextNode("Descargar como:"));
    for (const [formato, rotulo] of FORMATOS) {
      const btn = document.createElement("button");
      btn.append(iconoFormato(formato, 16), rotulo);
      btn.onclick = async () => {
        btn.disabled = true;
        try {
          const j = await api("/api/documentos/archivo", {method: "POST", headers: JSON_H, body: JSON.stringify({documento: doc, formato})});
          avisoChat("");
          descargarBase64(j.archivo);
        } catch (e) { if (e.message !== "auth") avisoChat(e.message); }
        btn.disabled = false;
      };
      fila.appendChild(btn);
    }
    b.appendChild(fila);
  }

  async function guardarAuto(b, doc) {
    const nota = linea("Guardando en Mis documentos...", "doc-nota");
    b.appendChild(nota);
    if (!chat.docId) chat.docId = nuevoId();
    try {
      await docs.guardar(chat.docId, doc);
      nota.textContent = "Guardado en Mis documentos. Puedes abrirlo después para corregirlo.";
    } catch (e) {
      if (e.message === "auth") return;
      nota.textContent = "No se pudo guardar en Mis documentos: " + e.message;
      nota.classList.add("error");
    }
  }

  function etiquetaDocs(abierto) {
    $("chatDocs").innerHTML = icono(abierto ? ATRAS : CARPETA) + (abierto ? "Volver al chat" : "Mis documentos");
  }

  function cerrarDocs() {
    $("chatCentro").classList.remove("ver-docs");
    etiquetaDocs(false);
  }

  function fechaDoc(segundos) {
    return new Date((segundos || 0) * 1000).toLocaleString("es-MX", {dateStyle: "short", timeStyle: "short"});
  }

  function filaDoc(d) {
    const fila = document.createElement("div");
    fila.className = "doc-fila";
    const info = document.createElement("div");
    info.className = "doc-info";
    info.appendChild(linea(d.titulo, "doc-titulo"));
    const rotulo = (FORMATOS.find(f => f[0] === d.formato) || [0, d.formato])[1];
    info.appendChild(linea(`${rotulo} · actualizado ${fechaDoc(d.actualizado)}`, "doc-meta"));
    const ver = document.createElement("button");
    ver.textContent = "Ver";
    ver.onclick = async () => {
      try { abrirPrevia((await docs.leer(d.id)).documento); }
      catch (e) { if (e.message !== "auth") $("docsLista").prepend(linea(e.message, "cambio-aviso error")); }
    };
    const abrir = document.createElement("button");
    abrir.className = "primary";
    abrir.textContent = "Abrir";
    abrir.onclick = () => abrirDoc(d.id);
    const renombrar = document.createElement("button");
    renombrar.textContent = "Renombrar";
    renombrar.onclick = () => renombrarDoc(d);
    const borrar = document.createElement("button");
    borrar.className = "danger";
    borrar.textContent = "Borrar";
    borrar.onclick = () => borrarDoc(d);
    const ico = iconoFormato(d.formato, 30);
    ico.className = "ico-formato doc-icono";
    fila.append(ico, info, ver, abrir, renombrar, borrar);
    return fila;
  }

  async function pintarDocs() {
    const cont = $("docsLista");
    cont.textContent = "";
    cont.appendChild(linea("Cargando...", "cambio-aviso"));
    try {
      const lista = await docs.listar();
      cont.textContent = "";
      if (!lista.length) cont.appendChild(linea("Todavía no hay documentos. Pídele uno al asistente y se guarda aquí solo.", "cambio-aviso"));
      lista.forEach(d => cont.appendChild(filaDoc(d)));
    } catch (e) {
      if (e.message === "auth") return;
      cont.textContent = "";
      cont.appendChild(linea(e.message, "cambio-aviso error"));
    }
  }

  async function abrirDoc(id) {
    if (chat.ocupado) return;
    try {
      const rec = await docs.leer(id);
      reiniciarChat(false);
      chat.historial = [
        {role: "user", content: `Abre el documento «${rec.titulo}» para modificarlo.`},
        {role: "assistant", content: "Tengo el documento abierto. Dime qué cambios quieres.", documento: rec.documento},
      ];
      chat.docId = id;
      cerrarDocs();
      const b = burbuja("asistente", `Abrí «${rec.titulo}». Dime qué quieres cambiar, por ejemplo: «agrega una fila con ...», «corrige el nombre de ...» o «pásalo a Excel». También puedes descargarlo otra vez.`);
      previaEnLinea(b, rec.documento);
      botonesFormato(b, rec.documento);
      $("chatTexto").focus();
    } catch (e) {
      if (e.message !== "auth") $("docsLista").prepend(linea(e.message, "cambio-aviso error"));
    }
  }

  async function renombrarDoc(d) {
    const nombre = prompt("Nuevo nombre del documento:", d.titulo);
    if (!nombre || !nombre.trim()) return;
    try {
      const rec = await docs.leer(d.id);
      rec.documento.titulo = nombre.trim().slice(0, 120);
      await docs.guardar(d.id, rec.documento);
      if (chat.docId === d.id) chat.historial.forEach(t => { if (t.documento) t.documento.titulo = rec.documento.titulo; });
      pintarDocs();
    } catch (e) {
      if (e.message !== "auth") $("docsLista").prepend(linea(e.message, "cambio-aviso error"));
    }
  }

  async function borrarDoc(d) {
    const si = await confirmar({
      titulo: "¿Borrar este documento?",
      texto: `«${d.titulo}» se borra de Mis documentos. Los archivos que ya descargaste no se tocan.`,
      ok: "Borrar", peligro: true,
    });
    if (!si) return;
    try {
      await docs.borrar(d.id);
      if (chat.docId === d.id) chat.docId = null;
      pintarDocs();
    } catch (e) {
      if (e.message !== "auth") $("docsLista").prepend(linea(e.message, "cambio-aviso error"));
    }
  }

  function reiniciarChat(saludar = true) {
    chat.historial = [];
    chat.docId = null;
    cerrarDocs();
    $("chatMensajes").textContent = "";
    $("chatEstado").textContent = "";
    $("chatEstado").className = "msg";
    if (saludar) burbuja("asistente", "Hola, puedo armar documentos (PDF si no indicas otro formato, también Excel, Word o PowerPoint) y editar productos de tus listas. Por ejemplo: «hazme el rol de limpieza de la semana» o «edita el producto 0035489 y ponle el precio 1300.90».");
  }

  async function enviarChat() {
    const texto = $("chatTexto").value.trim();
    if (!texto || chat.ocupado) return;
    chat.ocupado = true;
    $("chatEnviar").disabled = true;
    $("chatEstado").textContent = "";
    $("chatEstado").className = "msg";
    chat.historial.push({role: "user", content: texto});
    burbuja("usuario", texto);
    $("chatTexto").value = "";
    const espera = burbuja("asistente pensando", "Pensando...");
    try {
      const r = await fetch("/api/chat", {method: "POST", headers: JSON_H, body: JSON.stringify({mensajes: chat.historial})});
      if (r.status === 401) { location.href = "/login"; return; }
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(j.error || "No se pudo completar la solicitud.");
      espera.remove();
      const b = burbuja("asistente", j.respuesta || "Listo.");
      if (j.archivo) botonArchivo(b, j.archivo);
      if (j.documento) { previaEnLinea(b, j.documento); botonesFormato(b, j.documento); guardarAuto(b, j.documento); $("chatMensajes").scrollTop = $("chatMensajes").scrollHeight; }
      const turno = {role: "assistant", content: j.respuesta || ""};
      if (j.documento) turno.documento = j.documento;
      if (j.acciones && j.acciones.length) turno.acciones = j.acciones;
      chat.historial.push(turno);
      if (j.acciones && j.acciones.length) revisarCambios(b, j.acciones);
    } catch (e) {
      espera.remove();
      chat.historial.pop();
      $("chatTexto").value = texto;
      $("chatMensajes").lastElementChild.remove();
      $("chatEstado").textContent = e.message;
      $("chatEstado").className = "msg error";
    } finally {
      chat.ocupado = false;
      $("chatEnviar").disabled = false;
      $("chatTexto").focus();
    }
  }

  $("btnChat").onclick = () => { abrirChat(true); cerrarMenu(); };
  $("menuChat").onclick = abrirMenu;
  $("previaCerrar").onclick = cerrarPrevia;
  $("previa").addEventListener("click", e => { if (e.target === $("previa")) cerrarPrevia(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !$("previa").hidden) cerrarPrevia(); });
  $("chatNueva").onclick = () => { if (!chat.ocupado) reiniciarChat(); };
  $("chatDocs").onclick = () => {
    const abierto = $("chatCentro").classList.toggle("ver-docs");
    etiquetaDocs(abierto);
    if (abierto) pintarDocs();
    else $("chatTexto").focus();
  };
  $("chatEnviar").onclick = enviarChat;
  $("chatTexto").addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); enviarChat(); }
  });
  document.querySelector("aside").addEventListener("click", e => {
    if (e.target.closest("#listas [data-id], #nuevaLista, #btnArchivo, #btnCatalogo, #eliminarLista")) cerrarChat(true);
  }, true);
  window.addEventListener("popstate", () => {
    if (location.pathname === "/asistente") abrirChat(false);
    else cerrarChat(false);
  });

  reiniciarChat();
  if (location.pathname === "/asistente") abrirChat(false);
})();
