
const $ = id => document.getElementById(id);
const campos = ["nombre", "detalle", "codigo", "medida", "precio"];
const CLAVE = "etiquetas_db";
const ACTIVA = "etiquetas_activa";
const MAX_LISTA = 1000;
let nube = false;
let editIdx = null;
let copiaActiva = null;
let resultadosCopia = [];
const seleccion = new Set();
let seleccionDe = null;
let resaltar = null;

function nuevoId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }

function hoy() {
  const d = new Date(), p = n => String(n).padStart(2, "0");
  return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${String(d.getFullYear()).slice(2)}`;
}

function titulo(l) { return `${l.fecha}-${l.nombre}`; }

function listaVacia(nombre) {
  return { id: nuevoId(), fecha: hoy(), nombre: nombre || nombrePorDefecto(), creada: Date.now(), productos: [] };
}

function nombrePorDefecto() {
  const h = hoy();
  const delDia = db.listas.filter(l => l.fecha === h);
  const usados = new Set(delDia.map(l => l.nombre));
  let n = delDia.length + 1;
  while (usados.has("Lista " + n)) n++;
  return "Lista " + n;
}

function cargarLocal() {
  let d = null;
  try { d = JSON.parse(localStorage.getItem(CLAVE)); } catch (e) {}
  if (!(d && Array.isArray(d.listas) && d.listas.length)) {
    let viejos = [];
    try { viejos = JSON.parse(localStorage.getItem("productos") || "[]"); } catch (e) {}
    const id = nuevoId();
    d = { activa: id, listas: [{ id, nombre: "Lista 1", productos: viejos }] };
  }
  d.listas.forEach(l => { if (!l.fecha) l.fecha = hoy(); if (!l.creada) l.creada = 0; });
  return d;
}

let db = { activa: null, listas: [] };

function activa() { return db.listas.find(l => l.id === db.activa) || db.listas[0]; }

function esc(s) { return String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }

function formatoPrecio(p) {
  const n = parseFloat(String(p).replace(/[$,\s]/g, ""));
  return isNaN(n) ? p : "$" + n.toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
}

const NUBE = '<svg class="ic" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>';
function aviso(texto, error) {
  const el = $("nube");
  el.textContent = texto.replace(/^☁ /, "");
  if (texto.startsWith("☁ ")) el.insertAdjacentHTML("afterbegin", NUBE);
  el.style.color = error ? "var(--peligro)" : "var(--suave)";
}

const JSON_H = {"Content-Type": "application/json"};

function guardarLocal() { try { localStorage.setItem(CLAVE, JSON.stringify(db)); } catch (e) {} }

async function guardar(l) {
  if (!nube) { guardarLocal(); return; }
  aviso("Guardando...");
  try {
    const r = await fetch("/api/listas/" + l.id, {method: "PUT", headers: JSON_H, body: JSON.stringify(l)});
    if (r.status === 401) { location.href = "/login"; return; }
    if (!r.ok) throw new Error();
    aviso("☁ Guardado en la nube");
  } catch (e) { aviso("No se pudo guardar. Revisa tu conexión e inténtalo de nuevo.", true); }
}

async function borrarRemoto(id) {
  if (!nube) { guardarLocal(); return; }
  try {
    const r = await fetch("/api/listas/" + id, {method: "DELETE"});
    if (r.status === 401) { location.href = "/login"; return; }
    if (!r.ok) throw new Error();
    aviso("☁ Guardado en la nube");
  } catch (e) { aviso("No se pudo borrar en la nube.", true); }
}

function guardarActiva() {
  if (nube) { try { localStorage.setItem(ACTIVA, db.activa); } catch (e) {} }
  else guardarLocal();
}

async function traerDeLaNube() {
  const r = await fetch("/api/listas");
  if (r.status === 401) { location.href = "/login"; throw new Error("auth"); }
  if (!r.ok) throw new Error("sin nube");
  const listas = await r.json();
  listas.forEach(l => { if (!l.creada) l.creada = 0; });
  listas.sort((a, b) => a.creada - b.creada);
  return listas;
}

async function iniciar() {
  const local = cargarLocal();
  try {
    let listas = await traerDeLaNube();
    nube = true;
    db = { activa: null, listas };
    if (!listas.length) {
      const conDatos = local.listas.filter(l => l.productos.length);
      listas = conDatos.length ? conDatos : [listaVacia("Lista 1")];
      db.listas = listas;
      for (const l of listas) await guardar(l);
    }
    let guardada = null;
    try { guardada = localStorage.getItem(ACTIVA); } catch (e) {}
    db.activa = db.listas.find(l => l.id === guardada) ? guardada : db.listas[0].id;
    aviso("☁ Guardado en la nube");
  } catch (e) {
    if (e.message === "auth") return;
    nube = false;
    db = local;
    aviso("Modo local: las listas se guardan solo en este navegador.", true);
  }
  pintar();
  cargarSesion();
}

async function cargarSesion() {
  try {
    const r = await fetch("/api/yo");
    if (!r.ok) return;
    const y = await r.json();
    requiereClave = !!(y && y.auth);
    if (y && y.auth) {
      $("sesion").textContent = "Sesión: " + (y.usuario || "");
      $("sesion").hidden = false;
      $("salir").hidden = false;
    }
  } catch (e) {}
}
$("salir").onclick = () => { location.href = "/salir"; };

$("actualizar").onclick = async () => {
  if (!nube) return aviso("Modo local: no hay nube que actualizar.", true);
  aviso("Actualizando...");
  try {
    const listas = await traerDeLaNube();
    const actual = db.activa;
    db.listas = listas.length ? listas : [listaVacia("Lista 1")];
    db.activa = db.listas.find(l => l.id === actual) ? actual : db.listas[0].id;
    editIdx = null; limpiarCampos();
    pintar(); aviso("☁ Listas actualizadas");
  } catch (e) { aviso("No se pudo actualizar.", true); }
};

function pintarSidebar() {
  const q = normal($("buscar").value);
  const orden = [...db.listas].sort((a, b) => (b.creada || 0) - (a.creada || 0));
  const visibles = orden.filter(x => normal(titulo(x)).includes(q));
  $("listas").innerHTML = visibles.length
    ? visibles.map(x => `<button class="item ${x.id === db.activa ? "activa" : ""}" data-id="${x.id}" title="${esc(titulo(x))}">
        <span class="t">${esc(titulo(x))}</span><span class="n">${x.productos.length}</span></button>`).join("")
    : '<div class="vacio">Sin resultados.</div>';
}

function pintar() {
  const l = activa();
  db.activa = l.id;
  pintarSidebar();
  $("tituloPag").textContent = titulo(l);
  $("contador").textContent = l.productos.length;
  $("generar").disabled = $("limpiar").disabled = l.productos.length === 0;
  $("agregar").textContent = editIdx === null ? "Agregar a esta lista" : "Guardar cambios";
  $("cancelarEdicion").hidden = editIdx === null;
  if (copiaActiva !== l.id) { copiaActiva = l.id; $("msgCopia").textContent = ""; pintarCopia(); }
  if (seleccionDe !== l.id) { seleccion.clear(); seleccionDe = l.id; }
  const presentes = new Set(l.productos);
  seleccion.forEach(p => { if (!presentes.has(p)) seleccion.delete(p); });
  pintarSeleccion();
  const t = normal($("filtro").value);
  if (t && $("enTodas").checked) return pintarGlobal(t);
  if (!l.productos.length) {
    $("conteoFiltro").textContent = "";
    $("lista").innerHTML = '<div class="vacio">Esta lista todavía no tiene productos.</div>';
    return;
  }
  const visibles = l.productos.map((p, i) => ({ p, i })).filter(x => coincide(x.p, t));
  $("conteoFiltro").textContent = t ? `${visibles.length} de ${l.productos.length}` : "";
  if (!visibles.length) { $("lista").innerHTML = '<div class="vacio">Ningún producto de esta lista coincide con la búsqueda.</div>'; return; }
  const filas = visibles.map(({ p, i }) => `
    <tr data-fila="${i}" class="${i === editIdx ? "editando" : i === resaltar ? "resaltada" : p.editado ? "editada" : ""}">
      <td class="sel"><input type="checkbox" data-sel="${i}" ${seleccion.has(p) ? "checked" : ""} aria-label="Seleccionar para imprimir"></td>
      <td>${i + 1}</td><td>${esc(p.nombre)}</td><td>${esc(p.detalle)}</td>
      <td>${esc(p.codigo)}</td><td>${esc(p.medida)}</td>
      <td class="num">${esc(formatoPrecio(p.precio))}</td>
      <td style="white-space:nowrap"><button data-editar="${i}">Editar</button> <button class="danger" data-borrar="${i}">Quitar</button></td>
    </tr>`).join("");
  $("lista").innerHTML = `<div class="tabla"><table>
    <tr><th class="sel"><input type="checkbox" id="selTodos" title="Seleccionar todos los que se ven" aria-label="Seleccionar todos"></th><th>#</th><th>Nombre</th><th>Detalle</th><th>Código</th><th>Medida</th><th>Precio</th><th></th></tr>${filas}</table></div>`;
  pintarSeleccion();
}

function pintarSeleccion() {
  const l = activa(), n = seleccion.size, marcados = l.productos.filter(p => p.editado).length;
  $("generar").textContent = n ? `Generar PDF de ${n} seleccionado${n === 1 ? "" : "s"}` : "Generar PDF de esta lista";
  $("barraSel").hidden = !n && !marcados;
  $("textoSel").textContent = [n ? `${n} seleccionado${n === 1 ? "" : "s"} para imprimir` : "",
                               marcados ? `${marcados} modificado${marcados === 1 ? "" : "s"} (en verde)` : ""].filter(Boolean).join(" · ");
  $("quitarSel").hidden = !n;
  $("quitarMarcas").hidden = !marcados;
  const todos = $("selTodos");
  if (!todos) return;
  const casillas = [...document.querySelectorAll("#lista [data-sel]")];
  const si = casillas.filter(c => c.checked).length;
  todos.checked = si > 0 && si === casillas.length;
  todos.indeterminate = si > 0 && si < casillas.length;
}

$("lista").onchange = e => {
  const l = activa();
  const marcar = (casilla, si) => {
    const p = l.productos[+casilla.dataset.sel];
    casilla.checked = si;
    if (si) seleccion.add(p); else seleccion.delete(p);
  };
  if (e.target.id === "selTodos") { const si = e.target.checked; document.querySelectorAll("#lista [data-sel]").forEach(c => marcar(c, si)); }
  else if (e.target.dataset.sel !== undefined) marcar(e.target, e.target.checked);
  pintarSeleccion();
};
$("quitarSel").onclick = () => { seleccion.clear(); pintar(); };
$("quitarMarcas").onclick = () => { const l = activa(); l.productos.forEach(p => delete p.editado); pintar(); guardar(l); };

function sinMarca(p) { const { editado, ...resto } = p; return resto; }

function pintarGlobal(t) {
  const res = buscarEnTodas(db.listas, t, 200);
  $("conteoFiltro").textContent = res.length >= 200 ? "200 o más resultados (afina la búsqueda)" : `${res.length} resultado(s) en todas las listas`;
  if (!res.length) { $("lista").innerHTML = '<div class="vacio">No hay productos que coincidan en ninguna lista.</div>'; return; }
  const filas = res.map(r => `
    <tr class="${r.p.editado ? "editada" : ""}">
      <td>${esc(titulo(r.lista))}</td><td>${esc(r.p.nombre)}</td><td>${esc(r.p.detalle)}</td>
      <td>${esc(r.p.codigo)}</td><td>${esc(r.p.medida)}</td>
      <td class="num">${esc(formatoPrecio(r.p.precio))}</td>
      <td style="white-space:nowrap">
        <button data-g="editar" data-lista="${r.lista.id}" data-idx="${r.i}">Editar</button>
        <button data-g="ir" data-lista="${r.lista.id}" data-idx="${r.i}">Ver en su lista</button></td>
    </tr>`).join("");
  $("lista").innerHTML = `<div class="tabla"><table>
    <tr><th>Lista</th><th>Nombre</th><th>Detalle</th><th>Código</th><th>Medida</th><th>Precio</th><th></th></tr>${filas}</table></div>`;
}

function limpiarCampos() { campos.forEach(c => $(c).value = ""); }

function abrirMenu() { document.body.classList.add("menu-abierto"); }
function cerrarMenu() { document.body.classList.remove("menu-abierto"); }
$("menu").onclick = abrirMenu;
$("cerrarMenu").onclick = cerrarMenu;
$("velo").onclick = cerrarMenu;

$("listas").onclick = e => {
  const b = e.target.closest("[data-id]");
  if (!b) return;
  db.activa = b.dataset.id; editIdx = null; limpiarCampos(); limpiarFiltro();
  guardarActiva(); cerrarMenu(); pintar();
};

$("buscar").oninput = pintarSidebar;

$("nuevaLista").onclick = () => {
  const def = nombrePorDefecto();
  const entrada = prompt(`Nombre de la lista (se guarda como ${hoy()}-nombre).\nDeja vacío para usar "${def}":`, "");
  if (entrada === null) return;
  const l = listaVacia(entrada.trim() || def);
  db.listas.push(l); db.activa = l.id; editIdx = null; limpiarCampos(); limpiarFiltro();
  $("buscar").value = "";
  guardarActiva(); cerrarMenu(); pintar(); guardar(l); $("nombre").focus();
};

$("renombrar").onclick = () => {
  const l = activa();
  const nombre = prompt(`Nuevo nombre (la fecha ${l.fecha} se mantiene):`, l.nombre);
  if (!nombre || !nombre.trim()) return;
  l.nombre = nombre.trim(); pintar(); guardar(l);
};

$("duplicar").onclick = () => {
  const l = activa();
  const copia = listaVacia(l.nombre + " (copia)");
  copia.productos = JSON.parse(JSON.stringify(l.productos));
  db.listas.push(copia); db.activa = copia.id; editIdx = null; limpiarFiltro();
  guardarActiva(); pintar(); guardar(copia);
};

$("eliminarLista").onclick = async () => {
  const l = activa();
  const si = await confirmar({
    titulo: "¿Eliminar esta lista?",
    texto: `Se elimina la lista "${titulo(l)}" con sus ${l.productos.length} productos.\n` +
           (nube ? "Los productos NO se borran del catálogo ni de las demás listas." : sinCatalogo),
    ok: "Eliminar lista", peligro: true,
  });
  if (!si) return;
  if (!(await catalogar(l.productos))) { $("estado").textContent = "No se eliminó: no se pudieron asegurar los productos en el catálogo."; return; }
  db.listas = db.listas.filter(x => x.id !== l.id);
  editIdx = null; limpiarCampos(); limpiarFiltro();
  let nueva = null;
  if (!db.listas.length) { nueva = listaVacia("Lista 1"); db.listas.push(nueva); }
  db.activa = [...db.listas].sort((a, b) => (b.creada || 0) - (a.creada || 0))[0].id;
  guardarActiva(); pintar();
  await borrarRemoto(l.id);
  if (nueva) guardar(nueva);
};

$("agregar").onclick = () => {
  $("error").textContent = "";
  const p = {};
  campos.forEach(c => p[c] = $(c).value.trim());
  if (!p.nombre) { $("error").textContent = "Falta el nombre."; return $("nombre").focus(); }
  const num = parseFloat(p.precio.replace(/[$,\s]/g, ""));
  if (isNaN(num)) { $("error").textContent = "El precio no es válido (ej. 6819.18)."; return $("precio").focus(); }
  if ($("mayus").checked) ["nombre", "detalle", "medida"].forEach(c => p[c] = p[c].toUpperCase());
  const l = activa();
  if (editIdx !== null && l.productos[editIdx]) {
    const antes = l.productos[editIdx];
    if (antes.editado || campos.some(c => String(antes[c] ?? "") !== p[c])) p.editado = true;
    if (seleccion.delete(antes)) seleccion.add(p);
    l.productos[editIdx] = p;
  }
  else {
    if (l.productos.length >= MAX_LISTA) { $("error").textContent = `Una lista admite hasta ${MAX_LISTA} productos. Crea otra lista.`; return; }
    l.productos.push(p);
  }
  editIdx = null;
  limpiarCampos(); limpiarFiltro(); pintar(); guardar(l);
  catalogar([p]);
  $("nombre").focus();
};

$("cancelarEdicion").onclick = () => { editIdx = null; limpiarCampos(); pintar(); };

campos.forEach((c, i) => {
  $(c).addEventListener("keydown", e => {
    if (e.key !== "Enter") return;
    e.preventDefault();
    if (i === campos.length - 1) $("agregar").click();
    else $(campos[i + 1]).focus();
  });
});

function limpiarFiltro() { $("filtro").value = ""; $("enTodas").checked = false; resaltar = null; }
$("filtro").oninput = pintar;
$("enTodas").onchange = pintar;

$("lista").onclick = e => {
  const g = e.target.dataset.g;
  if (g) {
    const id = e.target.dataset.lista, i = +e.target.dataset.idx;
    db.activa = id; $("enTodas").checked = false; editIdx = null; limpiarCampos();
    guardarActiva();
    const p = activa().productos[i];
    if (p && g === "editar") { campos.forEach(c => $(c).value = p[c]); editIdx = i; }
    if (p && g === "ir") { resaltar = i; setTimeout(() => { resaltar = null; pintar(); }, 3000); }
    pintar();
    if (g === "editar") $("nombre").focus();
    const fila = document.querySelector(`tr[data-fila="${i}"]`);
    if (fila) fila.scrollIntoView({ block: "center" });
    return;
  }
  const l = activa();
  const b = e.target.dataset.borrar, ed = e.target.dataset.editar;
  if (b !== undefined) { quitarProducto(+b); return; }
  if (ed !== undefined) {
    const p = l.productos[+ed];
    campos.forEach(c => $(c).value = p[c]);
    editIdx = +ed; pintar(); $("nombre").focus();
  }
};

let modalFin = null, modalValidar = null;

function abrirModal(op) {
  return new Promise(resolve => {
    modalFin = resolve;
    modalValidar = op.validar || null;
    $("modalTitulo").textContent = op.titulo;
    $("modalTexto").textContent = op.texto || "";
    $("modalClaveWrap").hidden = !op.clave;
    $("modalClave").value = ""; $("modalError").textContent = "";
    $("modalOk").textContent = op.ok || "Aceptar";
    $("modalOk").className = op.peligro ? "peligro-solido" : "primary";
    $("modalOk").disabled = false;
    $("modal").hidden = false;
    (op.clave ? $("modalClave") : $("modalCancelar")).focus();
  });
}
function cerrarModal(valor) {
  $("modal").hidden = true;
  const f = modalFin; modalFin = null; modalValidar = null;
  if (f) f(valor);
}
const confirmar = op => abrirModal(op).then(v => v === true);
const pedirClave = op => abrirModal({ ...op, clave: true }).then(v => typeof v === "string" ? v : null);

$("modalOk").onclick = async () => {
  if ($("modalClaveWrap").hidden) return cerrarModal(true);
  const clave = $("modalClave").value;
  if (!clave) { $("modalError").textContent = "Escribe tu contraseña."; return $("modalClave").focus(); }
  if (modalValidar) {
    $("modalOk").disabled = true; $("modalError").textContent = "Verificando...";
    const error = await modalValidar(clave);
    $("modalOk").disabled = false;
    if (error) { $("modalError").textContent = error; $("modalClave").select(); return; }
  }
  cerrarModal(clave);
};
$("modalCancelar").onclick = () => cerrarModal(false);
$("modal").addEventListener("click", e => { if (e.target === $("modal")) cerrarModal(false); });
document.addEventListener("keydown", e => {
  if ($("modal").hidden) return;
  if (e.key === "Escape") cerrarModal(false);
  if (e.key === "Enter" && e.target === $("modalClave")) { e.preventDefault(); $("modalOk").click(); }
});

let requiereClave = false;
const catalogo = { mapa: new Map(), cargado: false, cargando: false };
const sinCatalogo = "Modo local: no hay catálogo, el producto se perdería si no está en otra lista.";

async function catalogar(productos) {
  const lista = unicos(productos);
  if (!nube || !lista.length) return true;
  try {
    for (let i = 0; i < lista.length; i += 1000) {
      const lote = lista.slice(i, i + 1000);
      const r = await fetch("/api/catalogo", {method: "POST", headers: JSON_H, body: JSON.stringify({productos: lote})});
      if (r.status === 401) { location.href = "/login"; return false; }
      if (!r.ok) throw new Error();
      const { claves } = await r.json();
      if (catalogo.cargado) lote.forEach((p, j) => catalogo.mapa.set(claves[j], { ...p }));
    }
    return true;
  } catch (e) {
    aviso("No se pudo guardar en el catálogo. Revisa tu conexión.", true);
    return false;
  }
}

async function quitarProducto(i) {
  const l = activa(), p = l.productos[i];
  if (!p) return;
  const si = await confirmar({
    titulo: "¿Quitar de esta lista?",
    texto: `${p.nombre}${p.codigo ? " (" + p.codigo + ")" : ""}\nSe quita solo de "${titulo(l)}".\n` +
           (nube ? "El producto NO se borra del catálogo ni de las demás listas." : sinCatalogo),
    ok: "Quitar", peligro: true,
  });
  if (!si) return;
  if (!(await catalogar([p]))) { $("estado").textContent = "No se quitó: no se pudo asegurar el producto en el catálogo."; return; }
  const j = l.productos.indexOf(p);
  if (j < 0) return;
  l.productos.splice(j, 1);
  if (editIdx !== null) { editIdx = null; limpiarCampos(); }
  pintar(); guardar(l);
}

$("limpiar").onclick = async () => {
  const l = activa();
  const n = l.productos.length;
  const si = await confirmar({
    titulo: "¿Vaciar esta lista?",
    texto: `Se quitan los ${n} productos de "${titulo(l)}" y la lista queda vacía.\n` +
           (nube ? "Los productos NO se borran del catálogo ni de las demás listas." : sinCatalogo),
    ok: "Vaciar lista", peligro: true,
  });
  if (!si) return;
  if (!(await catalogar(l.productos))) { $("estado").textContent = "No se vació: no se pudieron asegurar los productos en el catálogo."; return; }
  l.productos = []; editIdx = null; limpiarCampos(); pintar(); guardar(l);
};

async function cargarCatalogo(forzar) {
  if (catalogo.cargando) return;
  if (!nube) { $("catEstado").textContent = "El catálogo necesita la conexión a la nube (ahora estás en modo local)."; return; }
  if (catalogo.cargado && !forzar) { pintarCatalogo(); return; }
  catalogo.cargando = true; catalogo.cargado = false; catalogo.mapa = new Map();
  $("catEstado").textContent = "Cargando catálogo...";
  try {
    let cursor = "0", total = null;
    do {
      const r = await fetch("/api/catalogo?cursor=" + cursor);
      if (r.status === 401) { location.href = "/login"; return; }
      if (!r.ok) throw new Error();
      const d = await r.json();
      if (d.total != null) total = d.total;
      d.productos.forEach(([k, nombre, detalle, codigo, medida, precio]) => catalogo.mapa.set(k, { nombre, detalle, codigo, medida, precio }));
      cursor = d.cursor;
      $("catEstado").textContent = `Cargando catálogo... ${catalogo.mapa.size} de ${total == null ? "?" : total}`;
    } while (cursor !== "0");
    if (!catalogo.mapa.size) {
      const todos = db.listas.flatMap(l => l.productos);
      if (todos.length) {
        $("catEstado").textContent = `Llenando el catálogo con tus ${unicos(todos).length} productos...`;
        if (await catalogar(todos)) { catalogo.cargando = false; return cargarCatalogo(true); }
      }
    }
    catalogo.cargado = true;
  } catch (e) {
    $("catEstado").textContent = "No se pudo cargar el catálogo. Revisa tu conexión.";
  }
  catalogo.cargando = false;
  pintarCatalogo();
}

function contarCopias() {
  const cuentas = new Map();
  for (const l of db.listas) for (const p of l.productos) {
    const k = llaveLocal(p);
    const c = cuentas.get(k) || { copias: 0, listas: new Set() };
    c.copias++; c.listas.add(l.id); cuentas.set(k, c);
  }
  return cuentas;
}

function pintarCatalogo() {
  if (!catalogo.cargado) return;
  const t = normal($("catBuscar").value);
  $("catConteo").textContent = `${catalogo.mapa.size} productos`;
  if (!t) {
    $("catEstado").textContent = "Escribe un código o un nombre para buscar.";
    $("catResultados").innerHTML = "";
    return;
  }
  const hallados = [...catalogo.mapa.entries()].filter(([, p]) => coincide(p, t));
  const mostrados = hallados.slice(0, 100);
  $("catEstado").textContent = `${hallados.length} coincidencia(s)` + (hallados.length > 100 ? " (se muestran 100; afina la búsqueda)" : "");
  if (!mostrados.length) { $("catResultados").innerHTML = '<div class="vacio">No hay productos que coincidan.</div>'; return; }
  const cuentas = contarCopias();
  const filas = mostrados.map(([k, p]) => {
    const c = cuentas.get(llaveLocal(p));
    return `<tr>
      <td>${esc(p.codigo)}</td><td>${esc(p.nombre)}</td><td>${esc(p.detalle)}</td><td>${esc(p.medida)}</td>
      <td class="num">${esc(formatoPrecio(p.precio))}</td>
      <td>${c ? c.listas.size : 0} lista(s)</td>
      <td style="white-space:nowrap">
        <input type="text" class="cant" value="1" inputmode="numeric" title="Cantidad de copias" style="width:52px;padding:8px 6px;text-align:center">
        <button data-cat="agregar" data-k="${esc(k)}">Agregar a esta lista</button>
        <button class="danger" data-cat="eliminar" data-k="${esc(k)}">Eliminar</button></td>
    </tr>`;
  }).join("");
  $("catResultados").innerHTML = `<table>
    <tr><th>Código</th><th>Nombre</th><th>Detalle</th><th>Medida</th><th>Precio</th><th>En</th><th></th></tr>${filas}</table>`;
}

$("btnCatalogo").onclick = () => {
  cerrarMenu();
  $("panelCat").hidden = false;
  $("panelCat").scrollIntoView({behavior: "smooth", block: "start"});
  cargarCatalogo(false);
  $("catBuscar").focus();
};
$("catCerrar").onclick = () => { $("panelCat").hidden = true; };
$("catActualizar").onclick = () => cargarCatalogo(true);
$("catBuscar").oninput = pintarCatalogo;

$("catResultados").onclick = e => {
  const b = e.target.closest("[data-cat]");
  if (!b) return;
  const k = b.dataset.k, p = catalogo.mapa.get(k);
  if (!p) return;
  if (b.dataset.cat === "eliminar") { eliminarDelCatalogo(k); return; }
  const cant = Math.max(1, Math.min(99, parseInt(b.closest("tr").querySelector(".cant").value, 10) || 1));
  const l = activa();
  if (l.productos.length + cant > MAX_LISTA) { $("catEstado").textContent = `Una lista admite hasta ${MAX_LISTA} productos.`; return; }
  for (let i = 0; i < cant; i++) l.productos.push(sinMarca(p));
  pintar(); guardar(l); pintarCatalogo();
  $("catEstado").textContent = `Se agregó ${cant === 1 ? "1 copia" : cant + " copias"} de ${p.codigo || p.nombre} a "${titulo(l)}".`;
};

async function eliminarDelCatalogo(k) {
  const p = catalogo.mapa.get(k);
  if (!p) return;
  const llave = llaveLocal(p);
  const afectadas = db.listas.filter(l => l.productos.some(x => llaveLocal(x) === llave));
  const copias = afectadas.reduce((n, l) => n + l.productos.filter(x => llaveLocal(x) === llave).length, 0);
  const si = await confirmar({
    titulo: "¿Eliminar definitivamente?",
    texto: `${p.nombre}${p.codigo ? " (" + p.codigo + ")" : ""}\nSe borra del catálogo y de TODAS las listas donde aparece (${copias} copia(s) en ${afectadas.length} lista(s)).\n` +
           `Esta acción no se puede deshacer.${requiereClave ? "\nSe te pedirá tu contraseña." : ""}`,
    ok: "Continuar", peligro: true,
  });
  if (!si) return;
  const borrar = async clave => {
    try {
      const r = await fetch("/api/catalogo/eliminar", {method: "POST", headers: JSON_H, body: JSON.stringify({claves: [k], clave})});
      if (r.status === 401) { location.href = "/login"; return "Tu sesión venció."; }
      if (r.ok) return null;
      return (await r.json()).error || "No se pudo eliminar.";
    } catch (e) { return "Sin conexión. Inténtalo de nuevo."; }
  };
  if (requiereClave) {
    const clave = await pedirClave({ titulo: "Confirma con tu contraseña", texto: "Escribe tu contraseña para eliminar este producto.", ok: "Eliminar", peligro: true, validar: borrar });
    if (clave === null) return;
  } else {
    const error = await borrar("");
    if (error) { $("catEstado").textContent = error; return; }
  }
  catalogo.mapa.delete(k);
  for (const l of afectadas) l.productos = l.productos.filter(x => llaveLocal(x) !== llave);
  editIdx = null; limpiarCampos(); pintar(); pintarCatalogo();
  $("catEstado").textContent = `Eliminado: ${p.nombre}. Se quitó de ${afectadas.length} lista(s) y del catálogo.`;
  for (const l of afectadas) await guardar(l);
}

const icono = trazos => `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="ic">${trazos}</svg>`;
const SOL = icono('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>');
const LUNA = icono('<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>');
function pintarTema() {
  const claro = document.documentElement.dataset.tema === "claro";
  $("tema").innerHTML = claro ? LUNA + "Modo oscuro" : SOL + "Modo claro";
  document.querySelector('meta[name="theme-color"]').content = claro ? "#f4f5f7" : "#191919";
}
$("tema").onclick = () => {
  const claro = document.documentElement.dataset.tema !== "claro";
  document.documentElement.dataset.tema = claro ? "claro" : "";
  try { localStorage.setItem("etiquetas_tema", claro ? "claro" : "oscuro"); } catch (e) {}
  pintarTema();
};
pintarTema();

const PLANTILLA = "etiquetas_plantilla";
function plantillaElegida() {
  const r = document.querySelector('input[name="plantilla"]:checked');
  return r ? r.value : "2";
}
try {
  const g = localStorage.getItem(PLANTILLA);
  const r = g && document.querySelector(`input[name="plantilla"][value="${g}"]`);
  if (r) r.checked = true;
} catch (e) {}

const ORIENTACION = "etiquetas_orientacion";
let orientaciones = {};
try {
  const g = localStorage.getItem(ORIENTACION);
  orientaciones = g === "v" ? { "1": "v" } : g === "h" ? {} : JSON.parse(g) || {};
} catch (e) {}
function orientacionDe(formato) { return orientaciones[formato] || (formato === "tira" ? "v" : "h"); }

function mostrarOpciones() {
  const f = plantillaElegida();
  $("notaTira").hidden = f !== "tira";
  $("textoOrienta").textContent = f === "tira" ? "Orientación de la hoja:" : "Orientación:";
  document.querySelector(`input[name="orientacion"][value="${orientacionDe(f)}"]`).checked = true;
}
mostrarOpciones();

document.querySelectorAll('input[name="plantilla"]').forEach(r =>
  r.addEventListener("change", () => { try { localStorage.setItem(PLANTILLA, plantillaElegida()); } catch (e) {} mostrarOpciones(); }));
document.querySelectorAll('input[name="orientacion"]').forEach(r =>
  r.addEventListener("change", () => {
    orientaciones[plantillaElegida()] = r.value;
    try { localStorage.setItem(ORIENTACION, JSON.stringify(orientaciones)); } catch (e) {}
  }));

function pedidoPDF() {
  const f = plantillaElegida(), o = orientacionDe(f);
  const cambiada = o !== (f === "tira" ? "v" : "h");
  const valor = !cambiada ? f : f === "tira" ? "tirah" : f + "v";
  let nombre = f === "tira" ? "tiras 2 cm" : f === "grande" ? "8.5 x 11.5 cm" : `${f} por hoja`;
  if (cambiada) nombre += f === "tira" ? " horizontal" : " vertical";
  return { valor, sufijo: valor === "2" ? "" : ` (${nombre})` };
}

$("generar").onclick = async () => {
  const l = activa();
  const { valor: por, sufijo } = pedidoPDF();
  const productos = seleccion.size ? l.productos.filter(p => seleccion.has(p)) : l.productos;
  $("estado").textContent = "Generando PDF...";
  $("generar").disabled = true;
  try {
    const r = await fetch("/generar?plantilla=" + por, {method: "POST", headers: JSON_H, body: JSON.stringify(productos)});
    if (r.status === 401) { location.href = "/login"; return; }
    if (!r.ok) throw new Error((await r.json()).error || "Error al generar");
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const archivo = (titulo(l).replace(/\//g, "-").replace(/[^\w\-. ()]+/g, "_").trim() || "etiquetas")
      + sufijo;
    const a = document.createElement("a");
    a.href = url; a.download = archivo + ".pdf"; a.click();
    window.open(url, "_blank");
    $("estado").textContent = `Listo: ${archivo}.pdf descargado (${productos.length} producto${productos.length === 1 ? "" : "s"}).`;
  } catch (err) {
    $("estado").textContent = "Error: " + err.message;
  }
  $("generar").disabled = activa().productos.length === 0;
};

$("respaldar").onclick = () => {
  const blob = new Blob([JSON.stringify({listas: db.listas}, null, 2)], {type: "application/json"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "respaldo-etiquetas.json"; a.click();
};

$("restaurar").onclick = () => $("archivo").click();
$("archivo").onchange = async e => {
  const f = e.target.files[0];
  if (!f) return;
  try {
    const d = JSON.parse(await f.text());
    if (!d || !Array.isArray(d.listas) || !d.listas.length) throw new Error();
    if (!confirm(`Se agregarán ${d.listas.length} lista(s) del respaldo a las que ya tienes. ¿Continuar?`)) return;
    const ids = new Set(db.listas.map(l => l.id));
    for (const l of d.listas) {
      if (!l.fecha) l.fecha = hoy();
      if (!l.creada) l.creada = Date.now();
      if (!Array.isArray(l.productos)) l.productos = [];
      if (!l.id || ids.has(l.id)) l.id = nuevoId();
      ids.add(l.id);
      db.listas.push(l);
      await guardar(l);
      await catalogar(l.productos);
    }
    pintar();
  } catch (err) { alert("El archivo no es un respaldo válido."); }
  e.target.value = "";
};

// <<PURAS (funciones sin pantalla; se prueban aparte)
const normal = s => String(s == null ? "" : s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toUpperCase().trim();
const limpiarTexto = s => String(s == null ? "" : s).replace(/\s+/g, " ").trim();
const textoCelda = c => c ? limpiarTexto(c.w != null ? c.w : c.v) : "";

function parsePrecio(v) {
  if (typeof v === "number") return v;
  let s = String(v == null ? "" : v).replace(/[$\s]/g, "");
  if (!s) return NaN;
  const c = s.lastIndexOf(","), p = s.lastIndexOf(".");
  if (c >= 0 && p >= 0) {
    s = c > p ? s.replace(/\./g, "").replace(",", ".") : s.replace(/,/g, "");
  } else if (c >= 0) {
    s = (s.indexOf(",") === c && /,\d{1,2}$/.test(s)) ? s.replace(",", ".") : s.replace(/,/g, "");
  } else if (p >= 0) {
    if ((s.match(/\./g) || []).length > 1 || /\.\d{3}$/.test(s)) s = s.replace(/\./g, "");
  }
  return Number(s);
}

function dividirDescripcion(desc, max) {
  const palabras = limpiarTexto(desc).replace(/^["'“”]+|["'“”]+$/g, "").split(" ").filter(Boolean);
  const CORTES = /^(A|CON|SIN|TIPO|PARA|COD|MOD|MODELO)$/i;
  const esCorte = w => /\d/.test(w) || /[:(\/]/.test(w) || CORTES.test(w.replace(/[,;]+$/, ""));
  const nombre = [];
  let n = 0, i = 0;
  for (; i < palabras.length; i++) {
    const w = palabras[i];
    const sinComa = w.replace(/[,;]+$/, "");
    if (/^(DE|DEL|Y)$/i.test(sinComa) && nombre.length) {
      const sig = palabras[i + 1];
      if (sig && sinComa === w && !esCorte(sig) && n < max) { nombre.push(w); continue; }
      break;
    }
    if (nombre.length && (esCorte(w) || n >= max)) break;
    nombre.push(sinComa); n++;
    if (sinComa !== w) { i++; break; }
  }
  return { nombre: nombre.join(" "), detalle: palabras.slice(i).join(" ") };
}

function leerHoja(ws) {
  if (!ws || !ws["!ref"]) return { filas: [], r0: 0 };
  const r = XLSX.utils.decode_range(ws["!ref"]);
  const filas = [];
  for (let R = r.s.r; R <= r.e.r; R++) {
    const fila = [];
    for (let C = r.s.c; C <= r.e.c; C++) fila.push(ws[XLSX.utils.encode_cell({r: R, c: C})]);
    filas.push(fila);
  }
  return { filas, r0: r.s.r };
}

const PAT = {
  codigo: /^(ID_?SAP|ID|CODIGO|COD|SKU|CLAVE)$/,
  descripcion: /DESCRIP/,
  medida: /CREES|MEDIDA|UNIDAD|PRESENTACION/,
  precio: /PRECIO|IMPORTE|PRICE/,
};

function detectarEncabezado(filas) {
  let mejor = 0, mejorN = -1;
  filas.slice(0, 10).forEach((f, i) => {
    const n = f.filter(c => c && Object.values(PAT).some(p => p.test(normal(textoCelda(c))))).length;
    if (n > mejorN) { mejorN = n; mejor = i; }
  });
  return mejor;
}

function columnasAuto(encabezado) {
  const cols = {codigo: -1, descripcion: -1, medida: -1, precio: -1};
  encabezado.forEach((c, i) => {
    const t = normal(textoCelda(c));
    for (const k of ["medida", "descripcion", "precio", "codigo"]) {
      if (cols[k] < 0 && PAT[k].test(t)) { cols[k] = i; break; }
    }
  });
  return cols;
}

function construirProductos(filas, hdr, r0, cols, max, mayus) {
  const productos = [], sinPrecio = [];
  for (let i = hdr + 1; i < filas.length; i++) {
    const f = filas[i];
    const desc = cols.descripcion >= 0 ? textoCelda(f[cols.descripcion]) : "";
    if (!desc) continue;
    const celdaPrecio = cols.precio >= 0 ? f[cols.precio] : null;
    const precio = celdaPrecio ? parsePrecio(celdaPrecio.t === "n" ? celdaPrecio.v : textoCelda(celdaPrecio)) : NaN;
    if (!isFinite(precio) || precio < 0) { sinPrecio.push(i + r0 + 1); continue; }
    const d = dividirDescripcion(desc, max);
    const p = {
      nombre: d.nombre,
      detalle: d.detalle,
      codigo: cols.codigo >= 0 ? textoCelda(f[cols.codigo]) : "",
      medida: cols.medida >= 0 ? textoCelda(f[cols.medida]) : "",
      precio: precio.toFixed(2),
    };
    if (mayus) ["nombre", "detalle", "medida"].forEach(k => p[k] = p[k].toUpperCase());
    productos.push(p);
  }
  return { productos, sinPrecio };
}

function buscarProductos(listas, idActivo, consulta, nombreLista, limite) {
  const t = normal(consulta);
  if (!t) return [];
  const mapa = new Map();
  for (const l of listas) {
    if (l.id === idActivo) continue;
    for (const p of l.productos) {
      const cod = normal(p.codigo);
      const texto = normal([p.codigo, p.nombre, p.detalle, p.medida].join(" "));
      if (!texto.includes(t)) continue;
      const clave = [p.codigo, p.nombre, p.detalle, p.medida, p.precio].join("|");
      if (!mapa.has(clave)) {
        const puntos = cod === t ? 0 : cod.startsWith(t) ? 1 : cod.includes(t) ? 2 : 3;
        mapa.set(clave, { producto: p, listas: [], puntos });
      }
      const r = mapa.get(clave);
      const n = nombreLista(l);
      if (!r.listas.includes(n)) r.listas.push(n);
    }
  }
  return [...mapa.values()].sort((a, b) => a.puntos - b.puntos).slice(0, limite || 30);
}

function coincide(p, t) {
  if (!t) return true;
  const texto = normal([p.codigo, p.nombre, p.detalle, p.medida].join(" "));
  return t.split(" ").every(w => texto.includes(w));
}

function llaveLocal(p) {
  const limpio = s => limpiarTexto(s).toUpperCase();
  const c = limpio(p.codigo);
  return c || "N:" + [p.nombre, p.detalle, p.medida].map(limpio).join("|");
}

function unicos(productos) {
  return [...new Map(productos.map(p => [llaveLocal(p), p])).values()];
}

function buscarEnTodas(listas, t, limite) {
  const res = [];
  const orden = [...listas].sort((a, b) => (b.creada || 0) - (a.creada || 0));
  for (const l of orden) {
    for (let i = 0; i < l.productos.length; i++) {
      if (coincide(l.productos[i], t)) {
        res.push({ lista: l, i, p: l.productos[i] });
        if (res.length >= limite) return res;
      }
    }
  }
  return res;
}
// PURAS>>

function pintarCopia() {
  const q = $("buscarCopia").value;
  resultadosCopia = buscarProductos(db.listas, db.activa, q, titulo, 30);
  if (!q.trim()) { $("resultados").innerHTML = ""; return; }
  if (!resultadosCopia.length) {
    $("resultados").innerHTML = '<div class="vacio">No hay productos con ese código o nombre en las otras listas.</div>';
    return;
  }
  $("resultados").innerHTML = resultadosCopia.map((r, i) => {
    const p = r.producto;
    const donde = r.listas[0] + (r.listas.length > 1 ? ` y ${r.listas.length - 1} más` : "");
    return `<div class="res">
      <div class="info"><b>${esc(p.codigo || "sin código")}</b> ${esc(p.nombre)}
        <small>${esc([p.detalle, p.medida, formatoPrecio(p.precio)].filter(Boolean).join(" · "))}<br>En: ${esc(donde)}</small></div>
      <input type="text" class="cant" value="1" inputmode="numeric" title="Cantidad de copias" data-i="${i}">
      <button data-copiar="${i}">Copiar</button>
    </div>`;
  }).join("");
}

$("buscarCopia").oninput = () => { $("msgCopia").textContent = ""; pintarCopia(); };

$("resultados").onclick = e => {
  const i = e.target.dataset.copiar;
  if (i === undefined) return;
  const r = resultadosCopia[+i];
  const fila = e.target.closest(".res");
  const cant = Math.max(1, Math.min(99, parseInt(fila.querySelector(".cant").value, 10) || 1));
  const l = activa();
  if (l.productos.length + cant > MAX_LISTA) {
    $("msgCopia").textContent = `Una lista admite hasta ${MAX_LISTA} productos.`;
    return;
  }
  for (let k = 0; k < cant; k++) l.productos.push(sinMarca(r.producto));
  pintar(); guardar(l);
  $("msgCopia").textContent = `Se copió ${cant === 1 ? "1 vez" : cant + " veces"}: ${r.producto.codigo || r.producto.nombre}.`;
};

const imp = { libro: null, filas: [], hdr: 0, r0: 0 };
const selCols = { codigo: "mCodigo", descripcion: "mDescripcion", medida: "mMedida", precio: "mPrecio" };

function letraCol(i) { let s = "", n = i; do { s = String.fromCharCode(65 + n % 26) + s; n = Math.floor(n / 26) - 1; } while (n >= 0); return s; }

$("btnArchivo").onclick = () => { cerrarMenu(); $("archivoImp").click(); };

$("archivoImp").onchange = async e => {
  const f = e.target.files[0];
  if (!f) return;
  if (typeof XLSX === "undefined") { alert("No se pudo cargar el lector de archivos. Revisa tu conexión y recarga la página."); return; }
  try {
    imp.libro = XLSX.read(await f.arrayBuffer(), {type: "array", raw: true});
    $("tituloImp").textContent = "Importar: " + f.name;
    $("nombreImp").value = f.name.replace(/\.[^.]+$/, "").slice(0, 80);
    $("selHoja").innerHTML = imp.libro.SheetNames.map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join("");
    cargarHoja();
    $("panelImp").hidden = false;
    $("panelImp").scrollIntoView({behavior: "smooth", block: "start"});
  } catch (err) { alert("No pude leer ese archivo. ¿Es .ods, .xlsx, .xls o .csv?"); }
  e.target.value = "";
};

function cargarHoja() {
  const h = leerHoja(imp.libro.Sheets[$("selHoja").value]);
  imp.filas = h.filas; imp.r0 = h.r0;
  imp.hdr = detectarEncabezado(h.filas);
  const encabezado = h.filas[imp.hdr] || [];
  const opciones = '<option value="-1">(ninguna)</option>' + encabezado.map((c, i) =>
    `<option value="${i}">${letraCol(i)} – ${esc(textoCelda(c) || "(vacía)")}</option>`).join("");
  const auto = columnasAuto(encabezado);
  Object.entries(selCols).forEach(([k, id]) => { $(id).innerHTML = opciones; $(id).value = String(auto[k]); });
  vistaPrevia();
}

function productosImportar() {
  const cols = {};
  Object.entries(selCols).forEach(([k, id]) => cols[k] = +$(id).value);
  const max = Math.max(1, Math.min(10, parseInt($("palabras").value, 10) || 3));
  return construirProductos(imp.filas, imp.hdr, imp.r0, cols, max, $("mayus").checked);
}

function vistaPrevia() {
  const { productos, sinPrecio } = productosImportar();
  const listas = Math.ceil(productos.length / MAX_LISTA);
  $("importar").disabled = productos.length === 0;
  $("importar").textContent = productos.length
    ? `Crear ${listas > 1 ? listas + " listas" : "lista"} con ${productos.length} productos` : "Crear lista";
  let aviso = productos.length
    ? `Se encontraron ${productos.length} productos. Vista previa de los primeros 5:`
    : "No se encontraron productos. Revisa qué columna es la descripción y cuál el precio.";
  if (listas > 1) aviso += ` Como una lista admite ${MAX_LISTA}, se dividirá en ${listas} listas.`;
  if (sinPrecio.length) aviso += ` Se omitirán ${sinPrecio.length} fila(s) sin precio válido (filas ${sinPrecio.slice(0, 8).join(", ")}${sinPrecio.length > 8 ? "…" : ""}).`;
  $("msgImp").textContent = aviso;
  $("vistaImp").innerHTML = productos.length ? `<table>
    <tr><th>Nombre</th><th>Detalle</th><th>Código</th><th>Medida</th><th>Precio</th></tr>
    ${productos.slice(0, 5).map(p => `<tr><td>${esc(p.nombre)}</td><td>${esc(p.detalle)}</td><td>${esc(p.codigo)}</td><td>${esc(p.medida)}</td><td class="num">${esc(formatoPrecio(p.precio))}</td></tr>`).join("")}
    </table>` : "";
}

$("selHoja").onchange = cargarHoja;
Object.values(selCols).forEach(id => $(id).onchange = vistaPrevia);
$("palabras").oninput = vistaPrevia;

$("cancelarImp").onclick = () => { $("panelImp").hidden = true; };

$("importar").onclick = async () => {
  const { productos } = productosImportar();
  if (!productos.length) return;
  const base = $("nombreImp").value.trim() || "Importada";
  const partes = [];
  for (let i = 0; i < productos.length; i += MAX_LISTA) partes.push(productos.slice(i, i + MAX_LISTA));
  const nuevas = partes.map((prods, k) => {
    const l = listaVacia(partes.length > 1 ? `${base} (parte ${k + 1})` : base);
    l.creada += k;
    l.productos = prods;
    return l;
  });
  db.listas.push(...nuevas);
  db.activa = nuevas[0].id;
  editIdx = null; limpiarCampos(); limpiarFiltro();
  $("buscar").value = "";
  $("panelImp").hidden = true;
  pintar();
  $("estado").textContent = nuevas.length > 1
    ? `Listo: se crearon ${nuevas.length} listas con ${productos.length} productos en total.`
    : `Listo: se creó la lista "${titulo(nuevas[0])}" con ${productos.length} productos.`;
  guardarActiva();
  for (const l of nuevas) await guardar(l);
  await catalogar(productos);
};

const chat = {historial: [], ocupado: false};
const trazosDescarga = '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>';

function burbuja(clase, texto) {
  const b = document.createElement("div");
  b.className = "burbuja " + clase;
  b.textContent = texto;
  $("chatMensajes").appendChild(b);
  $("chatMensajes").scrollTop = $("chatMensajes").scrollHeight;
  return b;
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
  btn.innerHTML = icono(trazosDescarga);
  btn.appendChild(document.createTextNode(archivo.nombre));
  btn.onclick = () => descargarBase64(archivo);
  b.appendChild(btn);
}

function reiniciarChat() {
  chat.historial = [];
  $("chatMensajes").textContent = "";
  $("chatEstado").textContent = "";
  $("chatEstado").className = "msg";
  burbuja("asistente", "Hola, dime qué documento necesitas. Por ejemplo: un rol de limpieza, una lista de precios o una tabla de asistencia.");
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
  const espera = burbuja("asistente pensando", "Preparando tu documento...");
  try {
    const r = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({mensajes: chat.historial}),
    });
    if (r.status === 401) { location.href = "/login"; return; }
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || "No se pudo completar la solicitud.");
    espera.remove();
    const b = burbuja("asistente", j.respuesta || "Listo.");
    if (j.archivo) botonArchivo(b, j.archivo);
    const turno = {role: "assistant", content: j.respuesta || ""};
    if (j.documento) turno.documento = j.documento;
    chat.historial.push(turno);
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

$("btnChat").onclick = () => {
  if ($("panelChat").hidden) {
    $("panelChat").hidden = false;
    if (!$("chatMensajes").children.length) reiniciarChat();
  }
  $("panelChat").scrollIntoView({behavior: "smooth", block: "start"});
  $("chatTexto").focus();
  document.body.classList.remove("menu-abierto");
};
$("chatCerrar").onclick = () => { $("panelChat").hidden = true; };
$("chatNueva").onclick = () => { if (!chat.ocupado) reiniciarChat(); };
$("chatEnviar").onclick = enviarChat;
$("chatTexto").addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); enviarChat(); }
});

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}
let eventoInstalar = null;
window.addEventListener("beforeinstallprompt", e => {
  e.preventDefault();
  eventoInstalar = e;
  $("instalar").hidden = false;
});
$("instalar").onclick = async () => {
  if (!eventoInstalar) return;
  eventoInstalar.prompt();
  await eventoInstalar.userChoice;
  eventoInstalar = null;
  $("instalar").hidden = true;
};
window.addEventListener("appinstalled", () => { $("instalar").hidden = true; });

iniciar();
