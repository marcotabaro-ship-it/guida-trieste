#!/usr/bin/env python3
"""Costruisce la guida dal modello:
  index.html   versione per il telefono (GitHub Pages)
  stampa.html  versione impaginata per la carta (A4)
  sw.js        elenco dei file da tenere per l'uso senza rete
Con un argomento in piu scrive anche la versione artefatto nella cartella indicata.
Uso: python3 strumenti/impagina.py [cartella_artefatto]"""
import glob, html, json, os, re, sys
from PIL import Image

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RADICE)
VERSIONE = "trieste-v11"

modello = open("strumenti/modello.html", encoding="utf-8").read()
foto = json.load(open("foto/dati.json", encoding="utf-8"))

DESCRIZIONI = {
    "miramare": "Il castello di Miramare", "miramare-interno": "La sala del Trono", "parco": "Il parco di Miramare",
    "unita": "Piazza Unità d'Italia", "unita-sera": "Piazza Unità d'Italia di sera", "molo": "Il Molo Audace",
    "canale": "Il Canal Grande al tramonto", "spiridione": "Il tempio serbo-ortodosso di San Spiridione", "antonio": "La chiesa di Sant'Antonio Nuovo",
    "castello": "Il castello di San Giusto", "cattedrale": "La cattedrale di San Giusto", "arco": "L'Arco di Riccardo",
    "teatro": "Il Teatro Romano", "tram": "Il tram di Opicina", "tram-funicolare": "Il tram di Opicina nel tratto in città",
    "sanmarco": "L'ingresso del Caffè San Marco", "sinagoga": "La sinagoga di Trieste", "risiera": "La Risiera di San Sabba: l'edificio centrale",
    "grotta": "La Grotta Gigante", "revoltella": "Palazzo Revoltella in un dipinto di Albert Rieger", "carciotti": "Palazzo Carciotti",
    "nicolo": "San Nicolò dei Greci dalle Rive", "silvestro": "La basilica di San Silvestro", "specchi": "Piazza Unità dal Caffè degli Specchi",
    "jota": "Jota", "presnitz": "Presnitz", "golfo": "Il golfo di Trieste dallo spazio", "panorama": "Trieste e il golfo",
    "rive": "Le Rive", "borsa": "La Borsa Vecchia", "foro": "I resti della basilica civile romana, davanti al castello",
    "saba": "La statua di Umberto Saba", "bora": "Il porto in una giornata di bora", "joyce-targa": "La targa ai piedi della statua di Joyce",
    "municipio": "Il Municipio, sul fondo di piazza Unità", "lloyd": "Il palazzo del Lloyd, oggi sede della Regione",
    "fontana": "La fontana dei Quattro Continenti", "automi": "Micheze e Jacheze: gli automi originali, oggi al castello di San Giusto",
    "modello": "Palazzo Modello", "unita-1854": "Piazza Grande nel 1854, in un disegno di Marco Moro", "carlo6": "La statua di Carlo VI",
    "molo-bora": "Il Molo Audace con la bora", "prefettura": "Il Palazzo del Governo, oggi Prefettura",
    "borsa-1854": "Piazza della Borsa nel 1854, in un disegno di Marco Moro",
    "canale-1900": "Il Canal Grande verso il 1900, con i velieri ormeggiati fino a Sant'Antonio",
    "spiridione-interno": "San Spiridione, la cupola", "ponterosso": "La fontana del Giovannin in piazza Ponterosso",
    "tergesteo": "La galleria del Tergesteo", "aedes": "Palazzo Aedes, il «grattacielo rosso», all'imbocco del canale",
    "bartoli": "Casa Bartoli, di Max Fabiani", "nicolo-interno": "San Nicolò dei Greci, l'iconostasi",
    "cattedrale-mosaico": "San Giusto, il mosaico dell'abside destra", "cattedrale-interno": "L'interno della cattedrale",
    "caduti": "Il monumento ai Caduti, di Attilio Selva", "melone": "Il «melone» che stava in cima al campanile",
    "miramare-delegazione": "La delegazione messicana offre la corona a Massimiliano, dipinto di Cesare Dell'Acqua",
    "manet": "Édouard Manet, L'esecuzione dell'imperatore Massimiliano", "miramare-parterre": "Il castello dal parterre",
    "castelletto": "Il Castelletto", "miramare-carlotta": "Una delle stanze del piano terra", "massimiliano": "Massimiliano d'Asburgo",
    "carlotta": "Carlotta del Belgio, ritratto di Isidore Pils", "tram-carro": "Il carro-scudo spinge una vettura nel tratto a fune",
    "tram-incrocio": "L'incrocio tra due vetture", "tram-storico": "La vettura numero 6, del 1902",
    "tram-epoca": "Il tram alla fermata dell'Obelisco in una fotografia d'epoca",
    "napoleonica": "Il golfo dalla strada Napoleonica, durante la Barcolana del 2010", "napoleonica-rocce": "La Napoleonica verso Prosecco",
    "saba-targa": "La targa sulla libreria di via San Nicolò", "saba-ritratto": "Umberto Saba nel 1950, con Trieste sullo sfondo",
    "slataper": "Scipio Slataper", "svevo-violino": "Il violino di Italo Svevo", "sanmarco-interno": "L'interno del Caffè San Marco",
    "sanmarco-epoca": "Il Caffè San Marco in una fotografia d'epoca", "vecchietti": "«I vecchietti», la prima réclame Hausbrandt",
    "specchi-interno": "Il Caffè degli Specchi", "tommaseo-targa": "La lapide sul palazzo del Caffè Tommaseo",
    "sinagoga-interno": "L'interno della sinagoga", "sinagoga-menorah": "Una menorah della sinagoga",
    "risiera-ingresso": "L'ingresso tra i muri di cemento", "risiera-interno": "L'interno della Risiera",
    "molo-rosa": "L'epigrafe al centro della rosa dei venti", "molo-epoca": "Un piroscafo al molo San Carlo, ai primi del Novecento",
    "barcolana": "La Barcolana davanti a Miramare", "porto-1885": "Trieste e il porto nel 1885",
    "tlt-mappa": "Il Territorio Libero di Trieste, con la zona A e la zona B", "1945-carri": "Carri armati jugoslavi a Trieste, maggio 1945",
    "1954-ritorno": "I festeggiamenti per il ritorno di Trieste all'Italia, 1954", "grotta-colonna": "Una stalagmite della Grotta Gigante",
    "grotta-scala": "La Grande Caverna con le scale del percorso", "liptauer": "Liptauer", "kren": "Salsiccia con senape e kren",
    "putizza": "Putizza", "revoltella-ritratto": "Pasquale Revoltella, ritratto di Tito Agujari", "piazza-venezia": "Piazza Venezia",
    "cucherna": "La Tor Cucherna", "questura": "La Questura, già Casa del Fascio, sopra il teatro romano",
    "mariamaggiore": "Santa Maria Maggiore e, a destra, San Silvestro", "grisa": "Il santuario di Monte Grisa", "faro": "Il faro della Vittoria",
    "svevo": "La statua di Italo Svevo in piazza Hortis", "cavana": "Piazza Cavana",
    "joyce": "La statua di James Joyce sul Ponte Rosso", "gopcevich": "Palazzo Gopcevich sul Canal Grande", "verdi": "Il Teatro Verdi",
    "stellapolare": "Il Caffè Stella Polare", "giganti": "La Scala dei Giganti",
}

# --- immagini per il web
GRANDI = {"unita-sera", "panorama", "specchi", "miramare", "unita"}  # copertina e aperture a tutta larghezza
os.makedirs("img", exist_ok=True)
disponibili = {}
for chiave, v in foto.items():
    origine = v.get("locale")
    if not origine or not os.path.exists(origine):
        continue
    dest = "img/%s.jpg" % chiave
    if not os.path.exists(dest) or os.path.getmtime(dest) < os.path.getmtime(origine):
        im = Image.open(origine).convert("RGB")
        if chiave in GRANDI:
            im.thumbnail((1200, 1200))
            im.save(dest, quality=80, optimize=True, progressive=True)
        else:
            im.thumbnail((960, 960))
            im.save(dest, quality=72, optimize=True, progressive=True)
    w, h = Image.open(dest).size
    disponibili[chiave] = dict(v, src=dest, pw=w, ph=h)

OPERE = {"unita-1854", "borsa-1854", "miramare-delegazione", "manet", "carlotta", "revoltella-ritratto", "revoltella", "tlt-mappa",
         "vecchietti", "molo-epoca"}

def autore_pulito(v):
    a = (v.get("autore") or "").strip()
    if not a or "No machine-readable" in a:
        return "autore indicato su Wikimedia Commons"
    if "Unknown author" in a:
        return "autore sconosciuto"
    if len(a) % 2 == 0 and a[:len(a) // 2] == a[len(a) // 2:]:
        a = a[:len(a) // 2]
    if a.startswith("Original glass negative"):
        return "Mathew Brady Studio, Library of Congress"
    a = re.sub(r"\s*\(talk\)", "", a)
    a = re.sub(r"^The original uploader was\s*", "", a)
    a = re.sub(r"\s+at (Italian|Slovenian|English|German) Wikipedia.*$", "", a)
    if len(a) > 48:
        a = a[:48].rsplit(" ", 1)[0] + "…"
    return a

def licenza_pulita(v):
    l = (v.get("licenza") or "").strip()
    return "pubblico dominio" if l.lower() == "public domain" else l

def credito(v, chiave=""):
    licenza = licenza_pulita(v)
    return "%s: %s%s" % ("Immagine" if chiave in OPERE else "Foto", autore_pulito(v), (", " + licenza) if licenza else "")

usate = []
def riempi(m):
    classi, scelte = m.group(1), m.group(2).split("|")
    scelta = next((k for k in scelte if k in disponibili and k not in usate), None) or next((k for k in scelte if k in disponibili), None)
    if not scelta:
        return ""
    usate.append(scelta)
    v = disponibili[scelta]
    cosa = ""
    if "dida" in classi.split():
        if v["ph"] > v["pw"] * 1.12:
            classi += " verticale"
        cosa = '<span class="cosa">%s</span>' % html.escape(DESCRIZIONI.get(scelta, ""))
    return ('<figure class="%s pronta"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy">'
            '<figcaption>%s<a href="%s" target="_blank" rel="noopener">%s</a></figcaption></figure>') % (
        classi, v["src"], html.escape(DESCRIZIONI.get(scelta, ""), quote=True), v["pw"], v["ph"], cosa,
        html.escape(v.get("pagina") or "https://commons.wikimedia.org/", quote=True), html.escape(credito(v, scelta)))

# --- testi lunghi: approfondimenti delle tappe e capitoli
TESTI = {}
for f in sorted(glob.glob("strumenti/testi/*.html")):
    pezzi = re.split(r"<!-- == ([a-z0-9-]+) == -->", open(f, encoding="utf-8").read())
    for i in range(1, len(pezzi), 2):
        assert pezzi[i] not in TESTI, "chiave ripetuta: " + pezzi[i]
        TESTI[pezzi[i]] = pezzi[i + 1].strip()
senza_testo = []

def approfondimento(m):
    k = m.group(1)
    if not TESTI.get(k):
        senza_testo.append(k)
        return ""
    return ('<details class="approfondimento" id="piu-%s"><summary><span class="apri">Leggi di più</span>'
            '<span class="chiudi">Chiudi l\'approfondimento</span></summary><div class="testo-lungo">\n%s\n</div></details>') % (k, TESTI[k])

def capitolo(m):
    k = "capitolo-" + m.group(1)
    if not TESTI.get(k):
        senza_testo.append(k)
    return TESTI.get(k, "")

modello = re.sub(r"<!--approfondimento:([a-z0-9-]+)-->", approfondimento, modello)
modello = re.sub(r"<!--capitolo:([a-z0-9-]+)-->", capitolo, modello)

pagina = re.sub(r'<figure class="(foto[^"]*)" data-foto="([^"]+)"></figure>', riempi, modello)
pagina = pagina.replace('<div class="coppia"></div>', "")

# --- crediti fotografici
voci = []
for k in dict.fromkeys(usate + ["unita-sera"]):
    if k not in disponibili:
        continue
    v = disponibili[k]
    lic = html.escape(licenza_pulita(v))
    if v.get("licenza_url"):
        lic = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(v["licenza_url"], quote=True), lic)
    voci.append('<li>%s: <a href="%s" target="_blank" rel="noopener">%s</a>, %s</li>' % (
        html.escape(DESCRIZIONI.get(k, k)), html.escape(v.get("pagina") or "", quote=True),
        html.escape(autore_pulito(v)), lic))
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
stampa = pagina.replace(' loading="lazy"', "").replace("<details ", "<details open ")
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
    for x, y in [('L\'alloggio è già impostato. Con "Cambia" si scrive un altro indirizzo; con "Condividi la guida" si manda agli altri un link con alloggio e prenotazioni.',
                  'L\'alloggio è già impostato. Con "Cambia" si scrive un altro indirizzo, che resta salvato su questo telefono.'),
                 ("La scelta resta salvata su questo telefono.", "La scelta resta salvata su questo telefono: ognuno la imposta sul proprio.")]:
        assert x in corpo, x[:40]
        corpo = corpo.replace(x, y)
    testa = ('<title>Trieste in tre giorni</title>\n'
             '<meta name="claude:search" content="Guida di viaggio illustrata di Trieste per tre giorni, 1-3 gennaio 2027, in stile guida turistica: programma giorno per giorno con fotografie e carte, passeggiate in centro, tram di Opicina, Miramare, Grotta Gigante, San Giusto, Risiera di San Sabba. Chi la apre sceglie se prendere il tram di Opicina e scrive l\'ora delle visite prenotate: il programma si riordina da solo; imposta l\'alloggio, cambia gli orari delle tappe, scrive note e apre i percorsi in Google Maps.">\n'
             '<meta name="claude:viewport-fit-sides" content="cover">\n')
    open(os.path.join(dest, "trieste-in-tre-giorni.html"), "w", encoding="utf-8").write(testa + "<style>" + css + "</style>\n" + corpo)
    allegati = sorted(set(re.findall(r'(?:src="|url\()((?:img|fonts|mappe)/[^")]+)', testa + css + corpo))) + ["mappe/centro.jpg", "mappe/golfo.jpg"]
    json.dump(sorted(set(allegati)), open(os.path.join(dest, "allegati.json"), "w"), indent=1)

print("foto usate:", len(usate), "senza foto:", sorted(set(disponibili) - set(usate)))
parole = {k: len(re.sub(r"<[^>]+>", " ", v).split()) for k, v in TESTI.items()}
print("testi:", len(TESTI), "parole in tutto:", sum(parole.values()), "senza testo:", senza_testo)
print("  ", ", ".join("%s %d" % kv for kv in sorted(parole.items())))
