# STL pronti da stampare

Esportati da `case/*.scad` al commit indicato nel log di git. Già orientati per la stampa.
Se modifichi un `.scad`, riesportali (in cima al file `part = "..."`, F6, *File → Export → STL*).

| Cartella | Versione |
|---|---|
| `open-crimp/` | cella gru 300 kg, interruttore KCD11 |
| `open-crimp-slitta/` | cella gru, interruttore a slitta, posto per il filtro |
| `open-crimp-sottile/` | cella gru, slitta, LiPo 602535 da 6 mm (scatola più bassa) |
| `open-crimp-wh-c06/` | cella della WH-C06, slitta, filtro |

| File | Pezzo | Supporti | Note |
|---|---|---|---|
| `*-prova.stl` | pezzi di prova (coda con le USB, interruttore) | come il pezzo vero | **stampa questo per primo**, in PLA |
| `*-base.stl` | fondo con perni e viti | no | |
| `*-deck.stl` | piano interno con le tasche | no | |
| `*-rondelle.stl` | piastrina a due fori | no | **strati da 0,1 mm** |
| `*-lid.stl` | coperchio | sì, solo dal piatto, dentro (organici) | apertura sul piatto |

Impostazioni: `case/stampa/prusaslicer-petg.ini` (strato 0,2, 5 perimetri, 5 strati sopra/sotto, 20% riempimento).
PETG per il definitivo, coperchio di colore chiaro per vedere i LED.
