#!/usr/bin/env python3
"""Scarica i testi delle voci di Wikipedia usate come fonti durante la stesura della guida
e le miniature delle immagini presenti in quelle voci, per scegliere le fotografie.
Gira su GitHub Actions e salva tutto nel ramo "fonti", fuori dal sito pubblicato.
I testi di Wikipedia sono distribuiti con licenza CC BY-SA 4.0."""
import datetime, html, json, os, re, time, urllib.parse, urllib.request

UA = "GuidaTrieste/1.0 (https://github.com/marcotabaro-ship-it/guida-trieste; guida di viaggio personale)"
OGGI = datetime.date.today().isoformat()


def scarica(url, binario=False, tentativi=3):
    for n in range(tentativi):
        try:
            rich = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(rich, timeout=45) as r:
                dati = r.read()
            return dati if binario else dati.decode("utf-8")
        except Exception as e:
            print("  errore", n + 1, url[:110], repr(e)[:120], flush=True)
            time.sleep(4 * (n + 1))
    return None


def api(lang, **par):
    sito = "commons.wikimedia.org" if lang == "commons" else lang + ".wikipedia.org"
    par.update(action="query", format="json", redirects="1")
    testo = scarica("https://%s/w/api.php?%s" % (sito, urllib.parse.urlencode(par)))
    time.sleep(0.25)
    return json.loads(testo) if testo else {}


def pulisci(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s or "", flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return re.sub(r"\s+", " ", s).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u").replace("ß", "ss").replace("ö", "o").replace("ü", "u").replace("ä", "a")).strip("-")[:60]


# chiave: elenco di (lingua, titolo). Se il titolo non esiste si prende il primo risultato della ricerca.
VOCI = {
 "storia": [("it", "Storia di Trieste"), ("it", "Tergeste"), ("it", "Porto franco di Trieste"), ("it", "Territorio Libero di Trieste"),
            ("it", "Questione triestina"), ("it", "Zona d'operazioni del Litorale adriatico"), ("it", "Narodni dom (Trieste)"),
            ("it", "Guglielmo Oberdan"), ("en", "Trieste"), ("en", "Free Territory of Trieste"), ("de", "Triest"), ("de", "Geschichte Triests")],
 "citta": [("it", "Trieste"), ("it", "Borgo Teresiano"), ("it", "Borgo Giuseppino"), ("it", "Borgo Franceschino"), ("it", "Città Vecchia (Trieste)"),
           ("it", "Colle di San Giusto"), ("it", "Porto Vecchio (Trieste)"), ("it", "Rive (Trieste)"), ("it", "Cavana (Trieste)"),
           ("it", "Ghetto di Trieste"), ("it", "Viale XX Settembre (Trieste)"), ("it", "Barcola"), ("it", "Faro della Vittoria"), ("it", "Bora"),
           ("it", "Carso"), ("de", "Borgo Teresiano")],
 "miramare": [("it", "Castello di Miramare"), ("it", "Parco di Miramare"), ("it", "Massimiliano I del Messico"), ("it", "Carlotta del Belgio"),
              ("it", "Area marina protetta di Miramare"), ("en", "Miramare Castle"), ("de", "Schloss Miramare")],
 "unita": [("it", "Piazza Unità d'Italia"), ("it", "Palazzo del Municipio (Trieste)"), ("it", "Palazzo del Governo (Trieste)"),
           ("it", "Palazzo del Lloyd Triestino"), ("it", "Palazzo Stratti"), ("it", "Palazzo Modello"), ("it", "Palazzo Pitteri"),
           ("it", "Grand Hotel Duchi d'Aosta"), ("it", "Fontana dei Quattro Continenti"), ("it", "Lloyd Triestino"),
           ("en", "Piazza Unità d'Italia"), ("de", "Piazza dell'Unità d'Italia")],
 "molo": [("it", "Molo Audace"), ("it", "Audace (cacciatorpediniere 1916)"), ("it", "Barcolana"), ("de", "Molo Audace")],
 "teresiano": [("it", "Canal Grande (Trieste)"), ("it", "Ponte Rosso (Trieste)"), ("it", "Piazza del Ponterosso"),
               ("it", "Chiesa di Sant'Antonio Taumaturgo (Trieste)"), ("it", "Tempio serbo-ortodosso della Santissima Trinità e di San Spiridione"),
               ("it", "Palazzo Gopcevich"), ("it", "Palazzo Carciotti"), ("it", "Chiesa di San Nicolò dei Greci (Trieste)"),
               ("it", "Piazza della Borsa (Trieste)"), ("it", "Palazzo della Borsa Vecchia"), ("it", "Palazzo del Tergesteo"),
               ("it", "Teatro Lirico Giuseppe Verdi"), ("it", "Chiesa evangelica luterana (Trieste)"), ("en", "Saint Spyridon Church, Trieste"),
               ("de", "Canal Grande (Triest)"), ("de", "Sant'Antonio Nuovo")],
 "sangiusto": [("it", "Castello di San Giusto"), ("it", "Cattedrale di San Giusto (Trieste)"), ("it", "Giusto di Trieste"),
               ("it", "Civico museo di storia ed arte e orto lapidario"), ("it", "Monumento ai caduti di Trieste"),
               ("it", "Johann Joachim Winckelmann"), ("en", "Trieste Cathedral"), ("de", "Kathedrale von Triest"), ("de", "Castello di San Giusto")],
 "vecchia": [("it", "Arco di Riccardo"), ("it", "Teatro romano di Trieste"), ("it", "Basilica di San Silvestro (Trieste)"),
             ("it", "Chiesa di Santa Maria Maggiore (Trieste)"), ("it", "Tor Cucherna"), ("it", "Basilica paleocristiana di Trieste"),
             ("it", "Antiquarium di via Donota"), ("de", "Römisches Theater Triest")],
 "tram": [("it", "Tranvia di Opicina"), ("it", "Villa Opicina"), ("it", "Obelisco di Opicina"), ("it", "Strada Vicentina (Trieste)"),
          ("en", "Trieste–Opicina tramway"), ("de", "Straßenbahn Triest–Opicina")],
 "caffe": [("it", "Caffè San Marco"), ("it", "Caffè Tommaseo"), ("it", "Caffè degli Specchi"), ("it", "Antico Caffè Torinese"),
           ("it", "Caffè Stella Polare"), ("it", "Caffè storici di Trieste"), ("it", "Illycaffè"), ("it", "Hausbrandt"), ("en", "Caffè San Marco")],
 "sinagoga": [("it", "Sinagoga di Trieste"), ("it", "Comunità ebraica di Trieste"), ("it", "Museo della Comunità ebraica di Trieste Carlo e Vera Wagner"),
              ("en", "Synagogue of Trieste"), ("de", "Synagoge (Triest)")],
 "risiera": [("it", "Risiera di San Sabba"), ("en", "Risiera di San Sabba"), ("de", "Risiera di San Sabba"), ("it", "Odilo Globočnik")],
 "grotta": [("it", "Grotta Gigante"), ("en", "Grotta Gigante"), ("de", "Grotta Gigante"), ("it", "Osmiza"), ("it", "Terrano (vino)")],
 "revoltella": [("it", "Museo Revoltella"), ("it", "Pasquale Revoltella"), ("de", "Museo Revoltella")],
 "scrittori": [("it", "Italo Svevo"), ("it", "Umberto Saba"), ("it", "James Joyce"), ("it", "Libreria antiquaria Umberto Saba"),
               ("it", "Museo sveviano"), ("it", "Museo joyciano di Trieste"), ("it", "Scipio Slataper"), ("it", "Claudio Magris")],
 "tavola": [("it", "Cucina triestina"), ("it", "Jota (gastronomia)"), ("it", "Presnitz"), ("it", "Putizza"), ("it", "Buffet triestino"),
            ("it", "Gnocchi di susine"), ("it", "Cren")],
}
MASSIMO_FOTO = {"unita": 30, "teresiano": 30, "citta": 24, "miramare": 24, "sangiusto": 24, "vecchia": 20}
SCARTA = re.compile(r"(map|mappa|karte|plan|pianta|logo|stemma|wappen|coat|flag|bandiera|locator|icon|signature|firma|diagram|schema|commons|wiki)", re.I)


def leggi_voce(lang, titolo):
    """Restituisce (titolo vero, url, testo, elenco immagini) oppure None."""
    j = api(lang, titles=titolo, prop="extracts|info|images", explaintext="1", exsectionformat="wiki", exlimit="1", inprop="url", imlimit="500")
    for p in (j.get("query", {}).get("pages", {}) or {}).values():
        if "missing" in p or not p.get("extract"):
            return None
        return p.get("title"), p.get("fullurl"), p.get("extract"), [i["title"] for i in p.get("images", [])]
    return None


def cerca(lang, titolo):
    j = api(lang, list="search", srsearch=titolo, srlimit="1", srnamespace="0")
    r = j.get("query", {}).get("search", [])
    return r[0]["title"] if r else None


def miniature(chiave, nomi):
    """Scarica le miniature delle immagini ospitate su Wikimedia Commons."""
    cartella = "fonti/candidati/%s" % chiave
    os.makedirs(cartella, exist_ok=True)
    elenco, visti = [], set()
    puliti = []
    for n in nomi:
        nome = n.split(":", 1)[1] if ":" in n else n
        if nome.lower() in visti or not nome.lower().endswith((".jpg", ".jpeg")) or SCARTA.search(nome):
            continue
        visti.add(nome.lower())
        puliti.append(nome)
    limite = MASSIMO_FOTO.get(chiave, 16)
    for i in range(0, len(puliti), 40):
        if len(elenco) >= limite:
            break
        gruppo = puliti[i:i + 40]
        j = api("commons", titles="|".join("File:" + g for g in gruppo), prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth="500",
                iiextmetadatafilter="Artist|LicenseShortName|ImageDescription")
        pagine = {p.get("title", "").split(":", 1)[-1].replace("_", " "): p for p in (j.get("query", {}).get("pages", {}) or {}).values()}
        norm = {x["to"].split(":", 1)[-1]: x["from"].split(":", 1)[-1] for x in j.get("query", {}).get("normalized", [])}
        for titolo, p in pagine.items():
            if len(elenco) >= limite:
                break
            ii = (p.get("imageinfo") or [None])[0]
            if not ii or ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 1000:
                continue
            dati = scarica(ii.get("thumburl"), binario=True)
            time.sleep(0.35)
            if not dati or len(dati) < 3000:
                continue
            n = len(elenco) + 1
            with open("%s/%02d.jpg" % (cartella, n), "wb") as f:
                f.write(dati)
            m = ii.get("extmetadata", {})
            elenco.append({"n": n, "file": titolo, "w": ii.get("width"), "h": ii.get("height"),
                           "autore": pulisci(m.get("Artist", {}).get("value"))[:80], "licenza": pulisci(m.get("LicenseShortName", {}).get("value")),
                           "descrizione": pulisci(m.get("ImageDescription", {}).get("value"))[:160]})
    with open(cartella + "/elenco.json", "w", encoding="utf-8") as f:
        json.dump(elenco, f, ensure_ascii=False, indent=1)
    print("  miniature", chiave, len(elenco), "su", len(puliti), flush=True)


def main():
    indice = {}
    for chiave, voci in VOCI.items():
        os.makedirs("fonti/testi/%s" % chiave, exist_ok=True)
        indice[chiave] = []
        immagini = []
        for lang, titolo in voci:
            esito, modo = leggi_voce(lang, titolo), "diretto"
            if not esito:
                trovato = cerca(lang, titolo)
                esito, modo = (leggi_voce(lang, trovato) if trovato else None), "ricerca"
            if not esito:
                indice[chiave].append({"lingua": lang, "richiesto": titolo, "modo": "non trovato"})
                print("VOCE", chiave, lang, titolo, "-> NON TROVATA", flush=True)
                continue
            vero, url, testo, imm = esito
            nome = "fonti/testi/%s/%s-%s.txt" % (chiave, lang, slug(vero))
            with open(nome, "w", encoding="utf-8") as f:
                f.write("# %s\n# %s\n# Wikipedia (%s), licenza CC BY-SA 4.0, letto il %s\n\n%s\n" % (vero, url, lang, OGGI, testo))
            indice[chiave].append({"lingua": lang, "richiesto": titolo, "titolo": vero, "url": url, "modo": modo, "caratteri": len(testo), "file": nome})
            immagini += imm
            print("VOCE", chiave, lang, titolo, "->", vero, modo, len(testo), flush=True)
        try:
            miniature(chiave, immagini)
        except Exception as e:
            print("  miniature fallite", chiave, repr(e), flush=True)
    with open("fonti/indice.json", "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
