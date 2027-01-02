# Trieste in tre giorni

Guida di viaggio per l'1, il 2 e il 3 gennaio 2027.

- Guida per il telefono: https://marcotabaro-ship-it.github.io/guida-trieste/
- Versione da stampare: https://marcotabaro-ship-it.github.io/guida-trieste/stampa.html
- PDF già impaginato: `Trieste in tre giorni.pdf`

## File

- `index.html`, `stampa.html`, `sw.js`: generati, non si modificano a mano
- `strumenti/modello.html`: struttura della guida, programma, schede brevi e dati pratici; le modifiche si fanno qui
- `strumenti/testi/*.html`: i testi lunghi. Ogni blocco comincia con una riga `<!-- == chiave == -->`: le chiavi `capitolo-...` sono i capitoli (storia, forma della città, scrittori, tavola, fonti), le altre sono gli approfondimenti "Leggi di più" delle tappe. Una foto si inserisce con `<figure class="foto dida" data-foto="chiave"></figure>`
- Il programma dei tre giorni non è scritto a mano: lo calcola la parte dello script di `modello.html` compresa tra `PIANO-INIZIO` e `PIANO-FINE`, a partire dal giorno e dall'ora delle due visite prenotate (castello di Miramare e Grotta Gigante). Le prenotazioni di partenza sono in `PREN_BASE`; chi apre la guida le cambia nel riquadro "Le prenotazioni" e le schede si riordinano. Le schede dei tre giorni stanno nei contenitori `tappe-ven`, `tappe-sab`, `tappe-dom`, quelle fuori dal giro in `tappe-fuori`
- Dal 2 gennaio venerdì e sabato sono giornate fisse, scritte nelle funzioni `giornoVenerdi` e `giornoSabato` dentro `calcola`: venerdì è la giornata fuori Trieste, sabato è il giro a piedi con ritrovo al Parcheggio Saba Maggiore, in due versioni (con o senza tram di Opicina, campo `t` delle prenotazioni, scelta `#pren-t` all'inizio della giornata di sabato). Solo domenica si calcola ancora dalle due visite prenotate. Le coordinate dei luoghi aggiunti si chiedono a OpenStreetMap con `strumenti/coordinate.py`, che legge `strumenti/luoghi-extra.txt`.
- `strumenti/stampa.css`: impaginazione per la carta
- `strumenti/impagina.py`: costruisce `index.html`, `stampa.html` e `sw.js` dal modello
- `strumenti/scarica.py`, `strumenti/foto-scelte.json` e `.github/workflows/materiali.yml`: scaricano da Wikimedia Commons le foto elencate per nome in `foto-scelte.json`
- `strumenti/fonti.py` e `.github/workflows/fonti.yml`: scaricano nel ramo `fonti` i testi di Wikipedia usati come fonte e le miniature delle immagini candidate (non fanno parte del sito)
- `foto/` originali da Wikimedia Commons con `dati.json` (autore, licenza, pagina); `img/` le stesse foto ridotte per il web
- `mappe/` cartine OpenStreetMap; `dati/luoghi.json` coordinate da Nominatim
- `fonts/` caratteri Source Serif 4 e Source Sans 3 (licenza SIL OFL); `vendor/` Leaflet

## Aggiornare la guida

1. Modificare `strumenti/modello.html` oppure i file in `strumenti/testi/`.
2. Aumentare `VERSIONE` in `strumenti/impagina.py` (trieste-v7, v8...).
3. Eseguire `python3 strumenti/impagina.py` (serve Pillow).
4. Commit e push. Messaggio di commit: `Guida di Trieste: aggiornamento testi e orari`

## Crediti

Fotografie: Wikimedia Commons, autori e licenze nel capitolo "Crediti fotografici" della guida e in `foto/dati.json`.
Testi: scritti per questa guida a partire dalle fonti elencate nel capitolo "Da dove vengono le notizie" (siti ufficiali e voci di Wikipedia, queste ultime con licenza CC BY-SA 4.0).
Cartografia: © OpenStreetMap contributors.
