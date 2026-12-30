#!/usr/bin/env python3
"""Scarica le foto (Wikimedia Commons, licenza libera, con autore e licenza),
le cartine (OpenStreetMap) e le coordinate dei luoghi (Nominatim) della guida.
Gira su GitHub Actions; i risultati finiscono in foto/, mappe/ e dati/."""
import json, math, os, re, sys, time, html, io, urllib.parse, urllib.request

UA = "GuidaTrieste/1.0 (https://github.com/marcotabaro-ship-it/guida-trieste; guida di viaggio personale)"

def scarica(url, binario=False, tentativi=3):
    for n in range(tentativi):
        try:
            rich = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(rich, timeout=40) as r:
                dati = r.read()
            return dati if binario else dati.decode("utf-8")
        except Exception as e:
            print("  errore", n + 1, url[:110], repr(e)[:120], flush=True)
            time.sleep(3 * (n + 1))
    return None

def api(sito, **par):
    par.update(action="query", format="json", redirects="1")
    for n in range(4):
        testo = scarica("https://%s/w/api.php?%s" % (sito, urllib.parse.urlencode(par)))
        j = json.loads(testo) if testo else {}
        if "error" not in j:
            return j
        print("  errore dell'API", str(j["error"])[:140], flush=True)
        time.sleep(6 * (n + 1))
    return {}

def pulisci(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s or "", flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return re.sub(r"\s+", " ", s).strip()[:120]

# chiave: (voci di Wikipedia da provare, ricerca di riserva su Commons)
FOTO = {
 "miramare": ([("it", "Castello di Miramare")], "Castello di Miramare Trieste"),
 "parco": ([], "Parco di Miramare|Miramare park Trieste|Miramare giardino"),
 "unita": ([("it", "Piazza Unità d'Italia")], "Piazza Unità d'Italia Trieste"),
 "unita-sera": ([], "Piazza Unità d'Italia Trieste night"),
 "molo": ([("it", "Molo Audace")], "Molo Audace Trieste"),
 "canale": ([("it", "Canal Grande (Trieste)")], "Canal Grande Trieste"),
 "spiridione": ([("it", "Tempio serbo-ortodosso della Santissima Trinità e di San Spiridione"), ("en", "Saint Spyridon Church, Trieste")], "San Spiridione Trieste"),
 "antonio": ([("it", "Chiesa di Sant'Antonio Taumaturgo (Trieste)"), ("it", "Chiesa di Sant'Antonio Nuovo")], "Sant'Antonio Nuovo Trieste chiesa"),
 "castello": ([("it", "Castello di San Giusto")], "Castello di San Giusto Trieste"),
 "cattedrale": ([("it", "Cattedrale di San Giusto (Trieste)")], "Cattedrale di San Giusto Trieste"),
 "arco": ([("it", "Arco di Riccardo")], "Arco di Riccardo Trieste"),
 "teatro": ([("it", "Teatro romano di Trieste")], "Teatro romano Trieste"),
 "tram": ([("it", "Tranvia di Opicina"), ("en", "Trieste–Opicina tramway")], "Tram di Opicina"),
 "tram-funicolare": ([], "Tram Opicina funicolare carro scudo"),
 "napoleonica": ([("it", "Strada Vicentina")], "Strada Napoleonica|Napoleonica Trieste|Strada Vicentina Opicina"),
 "obelisco": ([], "Obelisco Opicina|Obelisk Opicina|Opicina obelisco"),
 "sanmarco": ([("it", "Caffè San Marco")], "Caffè San Marco Trieste"),
 "sinagoga": ([("it", "Sinagoga di Trieste")], "Sinagoga Trieste"),
 "risiera": ([("it", "Risiera di San Sabba")], "Risiera di San Sabba"),
 "grotta": ([("it", "Grotta Gigante")], "Grotta Gigante"),
 "revoltella": ([("it", "Museo Revoltella")], "Museo Revoltella Trieste"),
 "carciotti": ([("it", "Palazzo Carciotti")], "Palazzo Carciotti Trieste"),
 "borsa": ([("it", "Palazzo della Borsa Vecchia")], "Palazzo della Borsa Trieste|Piazza della Borsa Trieste|Borsa Vecchia"),
 "nicolo": ([("it", "Chiesa di San Nicolò dei Greci")], "San Nicolò dei Greci Trieste"),
 "silvestro": ([("it", "Basilica di San Silvestro (Trieste)")], "San Silvestro Trieste basilica"),
 "joyce": ([], "James Joyce Trieste statua|Joyce statue Trieste|Joyce Ponterosso"),
 "saba": ([], "Umberto Saba statua|Saba statue Trieste|Libreria Saba Trieste"),
 "tommaseo": ([("it", "Caffè Tommaseo")], "Caffè Tommaseo|Caffe Tommaseo Trieste"),
 "specchi": ([("it", "Caffè degli Specchi")], "Caffè degli Specchi Trieste"),
 "jota": ([("it", "Jota (gastronomia)"), ("it", "Jota")], "Jota Trieste minestra"),
 "presnitz": ([("it", "Presnitz")], "Presnitz"),
 "bora": ([("it", "Bora")], "Bora Trieste|Bora wind Trieste"),
 "golfo": ([("it", "Golfo di Trieste")], "Golfo di Trieste panorama"),
 "panorama": ([], "Trieste panorama Opicina|Trieste view from Opicina|Trieste panorama golfo"),
 "rive": ([], "Rive Trieste lungomare|Trieste waterfront Rive"),
 "ponterosso": ([], "Ponterosso Trieste|Piazza Ponterosso Trieste"),
 "foro": ([], "Basilica forense Trieste San Giusto|Foro romano Trieste San Giusto"),
 "miramare-interno": ([], "Castello di Miramare interno|Miramare castle interior"),
 "sanmarco-interno": ([], "Caffè San Marco interno|Caffè San Marco Trieste interior"),
 "risiera-interno": ([], "Risiera di San Sabba cortile|Risiera San Sabba interno"),
 "pepi": ([], "Buffet da Pepi|Buffet Trieste caldaia"),
}

def crediti(sito, file):
    j = api(sito, titles="File:" + file, prop="imageinfo", iiprop="url|extmetadata|size|mime", iiurlwidth="1400")
    for p in (j.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [None])[0]
        if not ii:
            continue
        m = ii.get("extmetadata", {})
        return {
            "file": file, "url": ii.get("thumburl") or ii.get("url"), "pagina": ii.get("descriptionurl"),
            "mime": ii.get("mime"), "w": ii.get("width"), "h": ii.get("height"),
            "autore": pulisci(m.get("Artist", {}).get("value")), "licenza": pulisci(m.get("LicenseShortName", {}).get("value")),
            "licenza_url": m.get("LicenseUrl", {}).get("value", ""),
        }
    return None

def da_voce(sito, titolo):
    j = api(sito + ".wikipedia.org", titles=titolo, prop="pageimages|coordinates", piprop="name", pilicense="free")
    for p in (j.get("query", {}).get("pages", {}) or {}).values():
        coord = (p.get("coordinates") or [None])[0]
        return p.get("pageimage"), coord, p.get("title"), "missing" in p
    return None, None, None, True

def da_ricerca(testo):
    j = api("commons.wikimedia.org", generator="search", gsrnamespace="6", gsrsearch=testo + " filetype:bitmap", gsrlimit="8",
            prop="imageinfo", iiprop="size|mime")
    pagine = sorted((j.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
    for p in pagine:
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") == "image/jpeg" and ii.get("width", 0) >= 900 and ii.get("width", 0) * 1.4 >= ii.get("height", 1):
            return p["title"].split(":", 1)[1]
    return None

def foto():
    os.makedirs("foto", exist_ok=True)
    esito = {}
    if os.path.exists("foto/dati.json"):
        esito = json.load(open("foto/dati.json", encoding="utf-8"))
    for chiave, (voci, ricerca) in FOTO.items():
        if esito.get(chiave, {}).get("locale") and os.path.exists(esito[chiave]["locale"]):
            continue
        print("FOTO", chiave, flush=True)
        voce = {"origine": None}
        file = None
        for sito, titolo in voci:
            nome, coord, vero, manca = da_voce(sito, titolo)
            print("  voce", sito, titolo, "->", vero, "manca" if manca else "", nome, flush=True)
            if coord and "lat" not in voce:
                voce["lat"], voce["lon"] = coord.get("lat"), coord.get("lon")
            if not manca and "voce" not in voce:
                voce["voce"] = "https://%s.wikipedia.org/wiki/%s" % (sito, urllib.parse.quote(vero.replace(" ", "_")))
            if nome and not nome.lower().endswith((".svg", ".png", ".gif")):
                file, voce["origine"] = nome, "voce"
                break
            time.sleep(0.3)
        if not file:
            for testo in ricerca.split("|"):
                file = da_ricerca(testo)
                print("  ricerca", testo, "->", file, flush=True)
                if file:
                    break
                time.sleep(0.4)
            if file:
                voce["origine"] = "ricerca"
        if file:
            c = crediti("commons.wikimedia.org", file)
            if c and c.get("url"):
                dati = scarica(c["url"], binario=True)
                if dati and len(dati) > 5000:
                    est = ".jpg" if c.get("mime") == "image/jpeg" else os.path.splitext(file)[1].lower()
                    with open("foto/%s%s" % (chiave, est), "wb") as f:
                        f.write(dati)
                    c["locale"] = "foto/%s%s" % (chiave, est)
                    voce.update(c)
                    print("  salvata", c["locale"], len(dati), c["autore"], c["licenza"], flush=True)
        esito[chiave] = voce
        time.sleep(0.5)
    with open("foto/dati.json", "w", encoding="utf-8") as f:
        json.dump(esito, f, ensure_ascii=False, indent=1)

# --- foto scelte a mano (nome esatto del file su Commons) e ricerche con piu' candidati
def da_ricerca_piu(testo, quanti=3):
    j = api("commons.wikimedia.org", generator="search", gsrnamespace="6", gsrsearch=testo + " filetype:bitmap", gsrlimit="12",
            prop="imageinfo", iiprop="size|mime")
    pagine = sorted((j.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
    nomi = []
    for p in pagine:
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") == "image/jpeg" and ii.get("width", 0) >= 900:
            nomi.append(p["title"].split(":", 1)[1])
        if len(nomi) >= quanti:
            break
    return nomi

def scelte():
    os.makedirs("foto/alt", exist_ok=True)
    esito = {}
    if os.path.exists("foto/dati.json"):
        esito = json.load(open("foto/dati.json", encoding="utf-8"))
    sc = json.load(open("strumenti/foto-scelte.json", encoding="utf-8"))
    for chiave, file in sc.get("file", {}).items():
        v = esito.get(chiave, {})
        if v.get("file") == file and v.get("locale") and os.path.exists(v["locale"]):
            continue
        print("SCELTA", chiave, file, flush=True)
        c = crediti("commons.wikimedia.org", file)
        if not c or not c.get("url"):
            print("  non trovata", flush=True)
            continue
        dati = scarica(c["url"], binario=True)
        if not dati or len(dati) < 5000:
            print("  scaricamento fallito", flush=True)
            continue
        with open("foto/%s.jpg" % chiave, "wb") as f:
            f.write(dati)
        c["locale"] = "foto/%s.jpg" % chiave
        c["origine"] = "scelta"
        for k in ("lat", "lon", "voce"):
            if k in v:
                c[k] = v[k]
        esito[chiave] = c
        print("  salvata", c["locale"], len(dati), c["autore"], c["licenza"], flush=True)
        time.sleep(0.6)
    with open("foto/dati.json", "w", encoding="utf-8") as f:
        json.dump(esito, f, ensure_ascii=False, indent=1)
    alt = {}
    if os.path.exists("foto/alt/dati.json"):
        alt = json.load(open("foto/alt/dati.json", encoding="utf-8"))
    for chiave, ricerche in sc.get("cerca", {}).items():
        if any(k.startswith(chiave + "-") for k in alt):
            continue
        nomi = []
        for testo in ricerche:
            for nome in da_ricerca_piu(testo, 3):
                if nome not in nomi:
                    nomi.append(nome)
            time.sleep(0.4)
        print("CERCA", chiave, nomi[:4], flush=True)
        for n, nome in enumerate(nomi[:4], 1):
            c = crediti("commons.wikimedia.org", nome)
            if not c or not c.get("url"):
                continue
            dati = scarica(c["url"], binario=True)
            if not dati or len(dati) < 5000:
                continue
            locale = "foto/alt/%s-%d.jpg" % (chiave, n)
            with open(locale, "wb") as f:
                f.write(dati)
            c["locale"] = locale
            alt["%s-%d" % (chiave, n)] = c
            print("  salvata", locale, len(dati), c["autore"], c["licenza"], flush=True)
            time.sleep(0.6)
    with open("foto/alt/dati.json", "w", encoding="utf-8") as f:
        json.dump(alt, f, ensure_ascii=False, indent=1)


# --- cartine
MAPPE = {  # nome: (zoom, lat sud, lat nord, lon ovest, lon est)
 "centro": (17, 45.6452, 45.6562, 13.7615, 13.7835),
 "golfo": (13, 45.600, 45.725, 13.680, 13.820),
 "opicina": (15, 45.668, 45.715, 13.755, 13.800),
 "miramare": (16, 45.6985, 45.7085, 13.7035, 13.7205),
}
def piastrella(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def mappe():
    from PIL import Image
    os.makedirs("mappe", exist_ok=True)
    esito = {}
    for nome, (z, sud, nord, ovest, est) in MAPPE.items():
        x0, y0 = piastrella(nord, ovest, z)
        x1, y1 = piastrella(sud, est, z)
        cx0, cy0, cx1, cy1 = int(x0), int(y0), int(x1), int(y1)
        col, rig = cx1 - cx0 + 1, cy1 - cy0 + 1
        print("MAPPA", nome, z, col, "x", rig, flush=True)
        tela = Image.new("RGB", (col * 256, rig * 256), "#dddddd")
        mancanti = 0
        for i in range(col):
            for k in range(rig):
                d = scarica("https://tile.openstreetmap.org/%d/%d/%d.png" % (z, cx0 + i, cy0 + k), binario=True)
                if d:
                    tela.paste(Image.open(io.BytesIO(d)).convert("RGB"), (i * 256, k * 256))
                else:
                    mancanti += 1
                time.sleep(0.25)
        tela.save("mappe/%s.jpg" % nome, quality=88)
        esito[nome] = {"z": z, "x0": cx0, "y0": cy0, "col": col, "rig": rig, "w": col * 256, "h": rig * 256, "mancanti": mancanti,
                       "crediti": "© OpenStreetMap contributors"}
    with open("mappe/dati.json", "w", encoding="utf-8") as f:
        json.dump(esito, f, indent=1)

# --- coordinate dei luoghi
LUOGHI = {
 "miramare": "Castello di Miramare, Trieste", "parco": "Parco di Miramare, Trieste", "unita": "Piazza Unità d'Italia, Trieste",
 "molo": "Molo Audace, Trieste", "ponterosso": "Ponte Rosso, Trieste", "antonio": "Chiesa di Sant'Antonio Taumaturgo, Trieste",
 "spiridione": "Chiesa di San Spiridione, Trieste", "carciotti": "Palazzo Carciotti, Trieste", "nicolo": "Chiesa di San Nicolò dei Greci, Trieste",
 "borsa": "Piazza della Borsa, Trieste", "castello": "Castello di San Giusto, Trieste", "cattedrale": "Cattedrale di San Giusto, Trieste",
 "foro": "Basilica forense, Trieste", "arco": "Arco di Riccardo, Trieste", "silvestro": "Basilica di San Silvestro, Trieste",
 "mariamaggiore": "Santa Maria Maggiore, Trieste", "teatro": "Teatro Romano, Trieste", "pepi": "Buffet da Pepi, Trieste",
 "dalmazia": "Piazza Dalmazia, Trieste", "oberdan": "Piazza Oberdan, Trieste", "obelisco": "Obelisco, Opicina, Trieste",
 "sanmarco": "Caffè San Marco, Trieste", "sinagoga": "Sinagoga, Via San Francesco d'Assisi, Trieste", "saba": "Libreria Antiquaria Umberto Saba, Trieste",
 "ventisettembre": "Viale XX Settembre, Trieste", "tommaseo": "Caffè Tommaseo, Trieste", "specchi": "Caffè degli Specchi, Trieste",
 "risiera": "Risiera di San Sabba, Trieste", "grotta": "Grotta Gigante, Sgonico", "revoltella": "Museo Revoltella, Trieste",
 "immaginario": "Immaginario Scientifico, Trieste", "hortis": "Piazza Attilio Hortis, Trieste", "goldoni": "Piazza Goldoni, Trieste",
}
def luoghi():
    os.makedirs("dati", exist_ok=True)
    esito = {}
    for chiave, q in LUOGHI.items():
        url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
            {"format": "json", "limit": 1, "q": q, "countrycodes": "it", "viewbox": "13.60,45.76,13.92,45.58", "bounded": 1})
        t = scarica(url)
        r = json.loads(t) if t else []
        if r:
            esito[chiave] = {"lat": float(r[0]["lat"]), "lon": float(r[0]["lon"]), "nome": r[0].get("display_name", "")[:140], "q": q}
        else:
            esito[chiave] = {"q": q}
        print("LUOGO", chiave, esito[chiave].get("lat"), esito[chiave].get("lon"), esito[chiave].get("nome", "NON TROVATO")[:70], flush=True)
        time.sleep(1.2)
    with open("dati/luoghi.json", "w", encoding="utf-8") as f:
        json.dump(esito, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    cosa = sys.argv[1:] or ["foto", "luoghi", "mappe"]
    for c in cosa:
        try:
            {"foto": foto, "luoghi": luoghi, "mappe": mappe, "scelte": scelte}[c]()
        except Exception as e:
            print("FALLITO", c, repr(e), flush=True)
