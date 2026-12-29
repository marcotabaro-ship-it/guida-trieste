/* Guida di Trieste: uso senza rete.
   I file della guida vengono salvati all'installazione; mappe e foto
   vengono salvate man mano che si vedono. */
var VERSIONE = "trieste-v4";
var BASE = [
  "./",
  "index.html",
  "manifest.webmanifest",
  "vendor/leaflet.js",
  "vendor/leaflet.css",
  "icons/icon-192.png",
  "icons/icon-512.png",
  "icons/apple-touch-icon.png"
];

self.addEventListener("install", function (evento) {
  evento.waitUntil(
    caches.open(VERSIONE).then(function (cache) { return cache.addAll(BASE); }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (evento) {
  evento.waitUntil(
    caches.keys().then(function (nomi) {
      return Promise.all(nomi.filter(function (n) { return n !== VERSIONE; }).map(function (n) { return caches.delete(n); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (evento) {
  var richiesta = evento.request;
  if (richiesta.method !== "GET") { return; }
  var url = new URL(richiesta.url);
  var stessaOrigine = url.origin === self.location.origin;

  if (stessaOrigine) {
    /* file della guida: prima la rete, per avere gli aggiornamenti; senza rete la copia salvata */
    evento.respondWith(
      fetch(richiesta).then(function (risposta) {
        var copia = risposta.clone();
        caches.open(VERSIONE).then(function (cache) { cache.put(richiesta, copia); });
        return risposta;
      }).catch(function () {
        return caches.match(richiesta).then(function (r) { return r || caches.match("index.html"); });
      })
    );
    return;
  }

  /* mappe, foto e dati di Wikipedia: prima la copia salvata, poi la rete */
  evento.respondWith(
    caches.match(richiesta).then(function (salvata) {
      if (salvata) { return salvata; }
      return fetch(richiesta).then(function (risposta) {
        if (risposta && (risposta.ok || risposta.type === "opaque")) {
          var copia = risposta.clone();
          caches.open(VERSIONE).then(function (cache) { cache.put(richiesta, copia); });
        }
        return risposta;
      });
    })
  );
});
