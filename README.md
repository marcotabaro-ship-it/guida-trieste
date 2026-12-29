# Trieste in tre giorni

Guida di viaggio per l'1, il 2 e il 3 gennaio 2027, da pubblicare con GitHub Pages e salvare sulla schermata Home del telefono.

## File

- `index.html`: tutta la guida (testi, stile, script)
- `sw.js`: uso senza rete
- `manifest.webmanifest`: nome, colori e icone dell'app
- `icons/`: icone
- `vendor/`: libreria Leaflet per le mappe
- `.nojekyll`: dice a GitHub Pages di pubblicare i file così come sono

## Pubblicazione su GitHub Pages

1. Su github.com creare un repository pubblico, per esempio `guida-trieste`.
2. "Add file" > "Upload files": trascinare tutto il contenuto di questa cartella, comprese le cartelle `icons` e `vendor` e il file `.nojekyll`.
   Messaggio di commit: `Guida di Trieste 1-3 gennaio 2027: prima pubblicazione`
3. Settings > Pages > Source: "Deploy from a branch", Branch `main`, cartella `/ (root)`, Save.
4. Dopo uno o due minuti la guida è su `https://NOMEUTENTE.github.io/guida-trieste/`.

## Aggiornamenti

Dopo ogni modifica a `index.html`, aumentare il numero in `sw.js` alla riga `var VERSIONE = "trieste-v4";`
(v5, v6...) e caricare entrambi i file.
Messaggio di commit: `Guida di Trieste: aggiornamento orari e tappe`

## Dati esterni

- Foto: immagine principale della voce di Wikipedia in italiano, solo con licenza libera, con autore e licenza letti da Wikimedia Commons.
- Mappe: OpenStreetMap.
