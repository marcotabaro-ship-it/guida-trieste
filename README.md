# Trieste in tre giorni

Guida di viaggio per l'1, il 2 e il 3 gennaio 2027.

- Guida per il telefono: https://marcotabaro-ship-it.github.io/guida-trieste/
- Versione da stampare: https://marcotabaro-ship-it.github.io/guida-trieste/stampa.html
- PDF già impaginato: `Trieste in tre giorni.pdf`

## File

- `index.html`, `stampa.html`, `sw.js`: generati, non si modificano a mano
- `strumenti/modello.html`: il testo della guida; le modifiche si fanno qui
- `strumenti/stampa.css`: impaginazione per la carta
- `strumenti/impagina.py`: costruisce `index.html`, `stampa.html` e `sw.js` dal modello
- `strumenti/scarica.py` e `.github/workflows/materiali.yml`: scaricano foto, cartine e coordinate
- `foto/` originali da Wikimedia Commons con `dati.json` (autore, licenza, pagina); `img/` le stesse foto ridotte per il web
- `mappe/` cartine OpenStreetMap; `dati/luoghi.json` coordinate da Nominatim
- `fonts/` caratteri Source Serif 4 e Source Sans 3 (licenza SIL OFL); `vendor/` Leaflet

## Aggiornare la guida

1. Modificare `strumenti/modello.html`.
2. Aumentare `VERSIONE` in `strumenti/impagina.py` (trieste-v6, v7...).
3. Eseguire `python3 strumenti/impagina.py` (serve Pillow).
4. Commit e push. Messaggio di commit: `Guida di Trieste: aggiornamento testi e orari`

## Crediti

Fotografie: Wikimedia Commons, autori e licenze nel capitolo "Crediti fotografici" della guida e in `foto/dati.json`.
Cartografia: © OpenStreetMap contributors.
