# Malachia — istruzioni per Claude

Progetto autonomo in `C:\stats\malachia`. Lingua di lavoro: italiano.

## Che cos'è

Pagine HTML autonome con mappe dell'Italia su anziani (65 anni e più) e ragazzi (5–18 anni), per provincia e per comune, costruite da dati Istat con script Python senza dipendenze.

## Provenienza

Nata il 6 dicembre 2026 da tre pagine prodotte il 5 e il 6 dicembre 2026 nella cartella `output/` di `C:\formazione-2027-2028`, e dagli script usati per costruirle.

## Struttura

```
pagine/    le pagine pubblicabili
scripts/   gli script che le generano, una cartella per pagina
dati/      i file Istat scaricati (non versionata)
lavoro/    i file intermedi (non versionata)
```

## Convenzioni

- Le pagine si rigenerano dagli script: una modifica fatta a mano in `pagine/` va riportata nel modello o nello script, oppure annotata nel `README.md`.
- Ogni pagina dichiara in fondo la fonte, la data di scarico e le scelte di metodo. Se cambia un criterio (classi d'età, soglie, comuni riuniti), si aggiorna la nota della pagina e il `README.md`.
- Dopo ogni rigenerazione si controlla che i totali coincidano con quelli nazionali riportati nel `README.md`, e si guarda la pagina nel browser.
- I dati Istat non si versionano e non si modificano.
- Niente pacchetti aggiuntivi senza motivo: gli script usano solo la libreria standard.
- I colori: blu per gli anziani, rosso per i ragazzi, grigio per il segno opposto a quello atteso.

## Comandi

Sono nel `README.md`, sezione «Come si rigenerano le pagine».
