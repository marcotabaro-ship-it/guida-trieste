"""Chiede a Nominatim (OpenStreetMap) le coordinate dei luoghi scritti in strumenti/luoghi-extra.txt,
una riga per luogo, e le salva in dati/luoghi-extra.json. Gira in GitHub Actions."""
import json, os, time, urllib.parse, urllib.request

esito = {}
for q in [r.strip() for r in open("strumenti/luoghi-extra.txt", encoding="utf-8") if r.strip()]:
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"format": "jsonv2", "limit": 3, "q": q, "countrycodes": "it"})
    req = urllib.request.Request(url, headers={"User-Agent": "guida-trieste/1.0 (github.com/marcotabaro-ship-it/guida-trieste)"})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    except Exception as e:
        r = [{"errore": str(e)}]
    esito[q] = [{k: x.get(k) for k in ("display_name", "lat", "lon", "category", "type", "errore") if x.get(k) is not None} for x in r]
    time.sleep(1.2)
os.makedirs("dati", exist_ok=True)
with open("dati/luoghi-extra.json", "w", encoding="utf-8") as f:
    json.dump(esito, f, ensure_ascii=False, indent=1)
print(json.dumps(esito, ensure_ascii=False, indent=1))
