#!/usr/bin/env python3
"""Costruisce la guida dal modello:
  index.html   versione per il telefono (GitHub Pages)
  stampa.html  versione impaginata per la carta (A4)
  sw.js        elenco dei file da tenere per l'uso senza rete
Con un argomento in piu scrive anche la versione artefatto nella cartella indicata.
Uso: python3 strumenti/impagina.py [cartella_artefatto]"""
import html, json, os, re, sys
from PIL import Image

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RADICE)
VERSIONE = "trieste-v5"

modello = open("strumenti/modello.html", encoding="utf-8").read()
foto = json.load(open("foto/dati.json", encoding="utf-8"))

DESCRIZIONI = {
    "miramare": "Il castello di Miramare", "miramare-interno": "Una sala del castello di Miramare", "parco": "Il parco di Miramare",
    "unita": "Piazza Unità d'Italia", "unita-sera": "Piazza Unità d'Italia di sera", "molo": "Il Molo Audace",
    "canale": "Il Canal Grande al tramonto", "spiridione": "Il tempio serbo-ortodosso di San Spiridione", "antonio": "La chiesa di Sant'Antonio Nuovo",
    "castello": "Il castello di San Giusto", "cattedrale": "La cattedrale di San Giusto", "arco": "L'Arco di Riccardo",
    "teatro": "Il Teatro Romano", "tram": "Il tram di Opicina", "tram-funicolare": "Il tram di Opicina nel tratto in città",
    "sanmarco": "L'ingresso del Caffè San Marco", "sinagoga": "La sinagoga di Trieste", "risiera": "La Risiera di San Sabba",
    "grotta": "La Grotta Gigante", "revoltella": "Palazzo Revoltella in un dipinto di Albert Rieger", "carciotti": "Palazzo Carciotti",
    "nicolo": "San Nicolò dei Greci dalle Rive", "silvestro": "La basilica di San Silvestro", "specchi": "Piazza Unità dal Caffè degli Specchi",
    "jota": "Jota", "presnitz": "Presnitz", "golfo": "Il golfo di Trieste dallo spazio", "panorama": "Trieste e il golfo",
    "rive": "Le Rive", "borsa": "Piazza della Borsa",
}

# --- immagini per il web
os.makedirs("img", exist_ok=True)
disponibili = {}
for chiave, v in foto.items():
    origine = v.get("locale")
    if not origine or not os.path.exists(origine):
        continue
    dest = "img/%s.jpg" % chiave
    if not os.path.exists(dest) or os.path.getmtime(dest) < os.path.getmtime(origine):
        im = Image.open(origine).convert("RGB")
        im.thumbnail((1200, 1200))
        im.save(dest, quality=80, optimize=True, progressive=True)
    w, h = Image.open(dest).size
    disponibili[chiave] = dict(v, src=dest, pw=w, ph=h)

def credito(v):
    autore = v.get("autore") or "autore indicato su Wikimedia Commons"
    licenza = v.get("licenza") or ""
    return "Foto: %s%s" % (autore, (", " + licenza) if licenza else "")

usate = []
def riempi(m):
    classi, scelte = m.group(1), m.group(2).split("|")
    scelta = next((k for k in scelte if k in disponibili and k not in usate), None) or next((k for k in scelte if k in disponibili), None)
    if not scelta:
        return ""
    usate.append(scelta)
    v = disponibili[scelta]
    return ('<figure class="%s pronta"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy">'
            '<figcaption><a href="%s" target="_blank" rel="noopener">%s</a></figcaption></figure>') % (
        classi, v["src"], html.escape(DESCRIZIONI.get(scelta, ""), quote=True), v["pw"], v["ph"],
        html.escape(v.get("pagina") or "https://commons.wikimedia.org/", quote=True), html.escape(credito(v)))

pagina = re.sub(r'<figure class="(foto[^"]*)" data-foto="([^"]+)"></figure>', riempi, modello)
pagina = pagina.replace('<div class="coppia"></div>', "")

# --- crediti fotografici
voci = []
for k in dict.fromkeys(usate + ["unita-sera"]):
    if k not in disponibili:
        continue
    v = disponibili[k]
    lic = html.escape(v.get("licenza") or "")
    if v.get("licenza_url"):
        lic = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(v["licenza_url"], quote=True), lic)
    voci.append('<li>%s: <a href="%s" target="_blank" rel="noopener">%s</a>, %s</li>' % (
        html.escape(DESCRIZIONI.get(k, k)), html.escape(v.get("pagina") or "", quote=True),
        html.escape(v.get("autore") or "autore indicato su Wikimedia Commons"), lic))
crediti = ('<section id="crediti">\n  <p class="capitolo">Fonti</p>\n  <h2>Crediti fotografici</h2>\n'
           '  <p class="sommario">Immagini da Wikimedia Commons, riprodotte secondo le licenze indicate.</p>\n  <ul>\n    %s\n  </ul>\n</section>\n\n</main>') % "\n    ".join(voci)
assert pagina.count("</main>") == 1
pagina = pagina.replace("</main>", crediti)

open("index.html", "w", encoding="utf-8").write(pagina)

# --- uso senza rete
base = ["./", "index.html", "stampa.html", "manifest.webmanifest", "vendor/leaflet.js", "vendor/leaflet.css",
        "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"]
base += sorted("fonts/" + f for f in os.listdir("fonts")) + sorted(set(disponibili[k]["src"] for k in usate + ["unita-sera"] if k in disponibili))
base += ["mappe/centro.jpg", "mappe/golfo.jpg"]
sw = open("sw.js", encoding="utf-8").read()
sw = re.sub(r'var VERSIONE = "[^"]*";', 'var VERSIONE = "%s";' % VERSIONE, sw)
sw = re.sub(r"var BASE = \[.*?\];", "var BASE = [\n  " + ",\n  ".join(json.dumps(b) for b in base) + "\n];", sw, flags=re.S)
open("sw.js", "w", encoding="utf-8").write(sw)

# --- versione da stampare
STILE_STAMPA = open("strumenti/stampa.css", encoding="utf-8").read()
stampa = pagina.replace(' loading="lazy"', "")
assert stampa.count("</head>") == 1 and stampa.count("<body>") == 1
stampa = stampa.replace("</head>", "<style>\n" + STILE_STAMPA + "\n</style>\n</head>")
stampa = stampa.replace("<body>", '<body>\n<div id="modo-stampa" hidden></div>\n<div class="barra-stampa"><span>Versione impaginata per la stampa in A4. Orari cambiati, alloggio e note salvati su questo dispositivo compaiono qui.</span>'
                        '<button type="button" id="stampa-ora">Stampa o salva in PDF</button></div>')
stampa = stampa.replace("<title>Trieste in tre giorni</title>", "<title>Trieste in tre giorni, da stampare</title>")
stampa = stampa.replace('<link rel="manifest" href="manifest.webmanifest">\n', "")
open("stampa.html", "w", encoding="utf-8").write(stampa)

# --- versione artefatto
if len(sys.argv) > 1:
    dest = sys.argv[1]
    os.makedirs(dest, exist_ok=True)
    css = re.search(r"<style>(.*?)</style>", pagina, re.S).group(1)
    corpo = pagina[pagina.index("<body>") + 6:pagina.rindex("</body>")]
    a = ".barra{position:sticky;top:0;z-index:1100;background:#a3241c;color:#fff;padding-top:env(safe-area-inset-top);"
    assert a in css
    css = css.replace(a, 'body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top, 0px);z-index:1150;background:#a3241c}\n'
                         ".barra{position:sticky;top:env(safe-area-inset-top, 0px);z-index:1100;background:#a3241c;color:#fff;")
    a = '<script src="vendor/leaflet.js"></script>'
    assert a in corpo
    corpo = corpo.replace(a, '<div id="modo-artefatto" hidden></div>')
    a = re.search(r'<div class="riquadro">\s*<p><b>Sul telefono\.</b>.*?</div>', corpo, re.S).group(0)
    corpo = corpo.replace(a, '<div class="riquadro">\n    <p><b>Sul telefono.</b> Per tenere la guida nella schermata Home: su iPhone, in Safari, tasto Condividi e poi "Aggiungi alla schermata Home"; su Android, in Chrome, menu con i tre puntini e poi "Aggiungi a schermata Home". Questa versione ha bisogno della connessione.</p>\n  </div>')
    for x, y in [('L\'indirizzo resta salvato su questo telefono. Con "Condividi la guida" si manda agli altri un link che lo contiene già.',
                  "L'indirizzo resta salvato su questo telefono: ognuno lo imposta sul proprio."),
                 ("Una volta salvato, l'alloggio compare sulle mappe, in alto c'è il tasto", "Una volta salvato, in alto c'è il tasto")]:
        assert x in corpo, x[:40]
        corpo = corpo.replace(x, y)
    testa = ('<title>Trieste in tre giorni</title>\n'
             '<meta name="claude:search" content="Guida di viaggio illustrata di Trieste per tre giorni, 1-3 gennaio 2027, in stile guida turistica: programma giorno per giorno con fotografie e carte, passeggiate in centro, tram di Opicina, Miramare, San Giusto, sinagoga, Risiera di San Sabba. Chi la apre imposta l\'alloggio, cambia gli orari delle tappe, scrive note e apre i percorsi in Google Maps.">\n'
             '<meta name="claude:viewport-fit-sides" content="cover">\n')
    open(os.path.join(dest, "trieste-in-tre-giorni.html"), "w", encoding="utf-8").write(testa + "<style>" + css + "</style>\n" + corpo)
    allegati = sorted(set(re.findall(r'(?:src="|url\()((?:img|fonts|mappe)/[^")]+)', testa + css + corpo))) + ["mappe/centro.jpg", "mappe/golfo.jpg"]
    json.dump(sorted(set(allegati)), open(os.path.join(dest, "allegati.json"), "w"), indent=1)

print("foto usate:", len(usate), "senza foto:", sorted(set(DESCRIZIONI) - set(usate)))
