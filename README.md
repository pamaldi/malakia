# Malachia

Mappe dell'Italia su anziani e ragazzi: quanti residenti con 65 anni e più e quanti fra 5 e 18 anni, per provincia e per comune, al 1° gennaio 2016 e al 1° gennaio 2026. Le pagine sono file HTML autonomi: si aprono nel browser con un doppio clic, senza server.

Progetto creato il 6 dicembre 2026.

## Le pagine

| File | Che cosa mostra |
|---|---|
| [pagine/italia-anziani-e-ragazzi-per-provincia.html](pagine/italia-anziani-e-ragazzi-per-provincia.html) | Per provincia, la quota di anziani e di ragazzi sulla popolazione nel 2026 e la variazione in punti percentuali dal 2016 |
| [pagine/italia-anziani-e-ragazzi-per-provincia-numeri-assoluti.html](pagine/italia-anziani-e-ragazzi-per-provincia-numeri-assoluti.html) | Per provincia, quante persone in più o in meno: mappe con cerchi proporzionali, barre contrapposte, tabella |
| [pagine/italia-anziani-e-ragazzi-per-comune.html](pagine/italia-anziani-e-ragazzi-per-comune.html) | Per comune, la variazione percentuale 2016–2026, con ricerca per nome e ingrandimento |
| [pagine/italia-ragazzi-e-anziani-per-provincia-e-per-comune.html](pagine/italia-ragazzi-e-anziani-per-provincia-e-per-comune.html) | In cima i riquadri con i numeri per l'Italia, il Nord, il Centro, il Sud e le Isole e le cinque province con la variazione più forte e più lieve per classe d'età; sotto, quattro mappe affiancate, per provincia e per comune: variazione percentuale 2016–2026 del numero di ragazzi e di anziani, con i nomi dei capoluoghi di provincia; il riquadro al passaggio del puntatore riporta la classe d'età della mappa e i residenti, con le variazioni |

Le pagine vanno tenute nella stessa cartella: la seconda rimanda alla prima.

## I dati

Tutti di Istat, scaricati il 5 e il 6 dicembre 2026. Non sono versionati: si riscaricano nella cartella `dati/`.

| Che cosa | Indirizzo |
|---|---|
| Popolazione residente per età al 1° gennaio 2026 (stima), per provincia | `https://demo.istat.it/data/posas/POSAS_2026_it_Province.zip` |
| La stessa, per comune | `https://demo.istat.it/data/posas/POSAS_2026_it_Comuni.zip` |
| Ricostruzione della popolazione intercensuaria per età, per provincia (contiene il 2016) | `https://demo.istat.it/data/ricostruzione/PopolazioneEta-Territorio-Province.zip` |
| La stessa, per comune (circa 100 MB) | `https://demo.istat.it/data/ricostruzione/PopolazioneEta-Territorio-Comuni.zip` |
| Confini delle unità amministrative al 1° gennaio 2024, versione generalizzata (cartella `Limiti01012024_g`) | sito Istat, pagina dei confini amministrativi; l'indirizzo esatto dell'archivio non è stato annotato |

## Come si rigenerano le pagine

Serve solo Python 3, senza pacchetti aggiuntivi. Gli script scrivono i file intermedi nella cartella da cui sono lanciati: conviene lanciarli da una cartella `lavoro/`, che non è versionata.

**Comuni** (da `lavoro/`, con `modello.html` copiato accanto):

```
python ../scripts/comuni/conta.py ../dati
python ../scripts/comuni/unita.py ../dati
python ../scripts/comuni/geo.py ../dati ../dati/Limiti01012024_g/ProvCM01012024_g
python ../scripts/comuni/pagina.py ../pagine/italia-anziani-e-ragazzi-per-comune.html
```

**Province, numeri assoluti** (parte dalla pagina delle percentuali, da cui prende i confini; `conta.py` cerca in `dati/` anche una copia di `scripts/province-percentuali/dati.json`, con cui confronta i conteggi):

```
python ../scripts/province-assoluti/conta.py ../dati conti.json
python ../scripts/province-assoluti/pagina.py ../pagine/italia-anziani-e-ragazzi-per-provincia.html conti.json ../pagine/italia-anziani-e-ragazzi-per-provincia-numeri-assoluti.html
```

**Province, percentuali**: `scripts/province-percentuali/build.py` compone la pagina da `template.html` e da un file `dati.json` con le quote per provincia. Il file `dati.json` è conservato accanto allo script; lo script che lo produceva dai dati Istat non è stato conservato. Nella pagina pubblicata due nomi con l'accento («Forlì-Cesena», «Vallée d'Aoste») sono stati corretti a mano il 6 dicembre 2026.

**Province e comuni, quattro mappe** (dalla radice del progetto; parte dalle due pagine già pubblicate: da quella per provincia prende i confini delle province, da quella per comune i conteggi e i confini dei comuni; lo script si ferma se i totali non sono quelli nazionali):

```
python scripts/province-e-comuni/pagina.py pagine/italia-anziani-e-ragazzi-per-provincia.html pagine/italia-anziani-e-ragazzi-per-comune.html pagine/italia-ragazzi-e-anziani-per-provincia-e-per-comune.html
```

Non ci sono test automatici. La verifica fatta finora: la somma delle province e quella dei comuni coincidono con i totali nazionali dei due anni (60.163.712 residenti nel 2016, 58.942.828 nel 2026), e i conteggi per provincia riproducono le quote della pagina delle percentuali.

## Scelte di metodo

- Le classi d'età sono 65 anni e più e 5–18 anni compiuti, estremi inclusi.
- Il dato 2026 è una stima provvisoria di Istat.
- Nella pagina comunale i comuni nati o fusi fra il 2016 e il 2026 sono riuniti, per confrontare gli stessi territori; l'elenco è nelle note della pagina e in `scripts/comuni/unita.py`.
- Nella pagina con le quattro mappe le province e i comuni usano le stesse soglie di colore; i valori provinciali sono la somma dei comuni entro i confini 2024, anche per il 2016: le quote 2016 di Pesaro e Urbino e di Rimini differiscono di 0,01 punti da quelle della pagina per provincia. In questa pagina i ragazzi sono in rosso, come da convenzione (nella pagina per provincia sono in arancione).
- Nella pagina con le quattro mappe la misura di mappe e graduatorie è la variazione percentuale del numero di persone; la percentuale sui residenti è riportata accanto, e i punti di differenza sono calcolati sulle due percentuali arrotondate, per coincidere con i valori che si leggono.
- Nella pagina comunale e in quella con le quattro mappe la percentuale non è calcolata dove la classe d'età contava meno di 30 residenti nel 2016.
