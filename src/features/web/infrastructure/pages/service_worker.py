"""Service worker de la app instalable."""

SERVICE_WORKER = """// Service worker mínimo: hace la página instalable y avisa si no hay internet.
// No guarda listas ni respuestas de la API (siempre se piden en línea).
const CACHE = "etiquetas-v1";
const SIN_RED = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>" +
  "<title>Sin conexión</title><body style='font-family:system-ui,sans-serif;background:#191919;color:#f1f1f1;" +
  "display:grid;place-items:center;min-height:100vh;margin:0;text-align:center'><div><h1>Sin conexión</h1>" +
  "<p>Conéctate a internet para usar el generador de etiquetas.</p></div>";

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.put("/sin-conexion", new Response(SIN_RED, {headers: {"Content-Type": "text/html; charset=utf-8"}})))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", e => {
  if (e.request.mode === "navigate") {
    e.respondWith(fetch(e.request).catch(() => caches.match("/sin-conexion")));
  }
});
"""
