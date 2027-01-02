/* Guida di Trieste: uso senza rete.
   I file della guida vengono salvati all'installazione; mappe e foto
   vengono salvate man mano che si vedono. */
var VERSIONE = "trieste-v11";
var BASE = [
  "./",
  "index.html",
  "stampa.html",
  "manifest.webmanifest",
  "vendor/leaflet.js",
  "vendor/leaflet.css",
  "icons/icon-192.png",
  "icons/icon-512.png",
  "icons/apple-touch-icon.png",
  "fonts/source-sans-3-latin-400-normal.woff2",
  "fonts/source-sans-3-latin-600-normal.woff2",
  "fonts/source-sans-3-latin-700-normal.woff2",
  "fonts/source-serif-4-latin-400-italic.woff2",
  "fonts/source-serif-4-latin-400-normal.woff2",
  "fonts/source-serif-4-latin-600-normal.woff2",
  "fonts/source-serif-4-latin-700-normal.woff2",
  "img/1945-carri.jpg",
  "img/1954-ritorno.jpg",
  "img/aedes.jpg",
  "img/antonio.jpg",
  "img/arco.jpg",
  "img/automi.jpg",
  "img/barcolana.jpg",
  "img/bartoli.jpg",
  "img/bora.jpg",
  "img/borsa-1854.jpg",
  "img/borsa.jpg",
  "img/caduti.jpg",
  "img/canale-1900.jpg",
  "img/canale.jpg",
  "img/carciotti.jpg",
  "img/carlotta.jpg",
  "img/castelletto.jpg",
  "img/castello.jpg",
  "img/cattedrale-interno.jpg",
  "img/cattedrale-mosaico.jpg",
  "img/cattedrale.jpg",
  "img/cavana.jpg",
  "img/cucherna.jpg",
  "img/fontana.jpg",
  "img/foro.jpg",
  "img/giganti.jpg",
  "img/gopcevich.jpg",
  "img/grisa.jpg",
  "img/grotta-colonna.jpg",
  "img/grotta-scala.jpg",
  "img/grotta.jpg",
  "img/jota.jpg",
  "img/joyce-targa.jpg",
  "img/joyce.jpg",
  "img/kren.jpg",
  "img/liptauer.jpg",
  "img/lloyd.jpg",
  "img/manet.jpg",
  "img/mariamaggiore.jpg",
  "img/massimiliano.jpg",
  "img/melone.jpg",
  "img/miramare-carlotta.jpg",
  "img/miramare-delegazione.jpg",
  "img/miramare-interno.jpg",
  "img/miramare-parterre.jpg",
  "img/miramare.jpg",
  "img/molo-bora.jpg",
  "img/molo-epoca.jpg",
  "img/molo-rosa.jpg",
  "img/molo.jpg",
  "img/municipio.jpg",
  "img/napoleonica-rocce.jpg",
  "img/napoleonica.jpg",
  "img/nicolo-interno.jpg",
  "img/nicolo.jpg",
  "img/panorama.jpg",
  "img/parco.jpg",
  "img/piazza-venezia.jpg",
  "img/ponterosso.jpg",
  "img/porto-1885.jpg",
  "img/prefettura.jpg",
  "img/presnitz.jpg",
  "img/putizza.jpg",
  "img/questura.jpg",
  "img/revoltella-ritratto.jpg",
  "img/revoltella.jpg",
  "img/risiera-ingresso.jpg",
  "img/risiera-interno.jpg",
  "img/risiera.jpg",
  "img/rive.jpg",
  "img/saba-ritratto.jpg",
  "img/saba-targa.jpg",
  "img/saba.jpg",
  "img/sanmarco-epoca.jpg",
  "img/sanmarco-interno.jpg",
  "img/sanmarco.jpg",
  "img/silvestro.jpg",
  "img/sinagoga-interno.jpg",
  "img/sinagoga-menorah.jpg",
  "img/sinagoga.jpg",
  "img/slataper.jpg",
  "img/specchi.jpg",
  "img/spiridione-interno.jpg",
  "img/spiridione.jpg",
  "img/stellapolare.jpg",
  "img/svevo.jpg",
  "img/teatro.jpg",
  "img/tergesteo.jpg",
  "img/tlt-mappa.jpg",
  "img/tommaseo-targa.jpg",
  "img/tram-carro.jpg",
  "img/tram-epoca.jpg",
  "img/tram-funicolare.jpg",
  "img/tram-incrocio.jpg",
  "img/tram-storico.jpg",
  "img/tram.jpg",
  "img/unita-1854.jpg",
  "img/unita-sera.jpg",
  "img/unita.jpg",
  "img/vecchietti.jpg",
  "img/verdi.jpg",
  "mappe/centro.jpg",
  "mappe/golfo.jpg"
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
