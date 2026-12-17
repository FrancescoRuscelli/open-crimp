# STL pronti da stampare

Esportati da `case/*.scad` al commit indicato nel log di git. Già orientati per la stampa.
Se modifichi un `.scad`, riesportali (in cima al file `part = "..."`, F6, *File → Export → STL*).

| Cartella | Versione |
|---|---|
| `open-crimp/` | cella gru 300 kg, interruttore KCD11 |
| `open-crimp-slitta/` | cella gru, interruttore a slitta, posto per il filtro |
| `open-crimp-sottile/` | cella gru, slitta, LiPo 602535 da 6 mm (scatola più bassa) |
| `open-crimp-wh-c06/` | **Non stampare per la BX fotografata**: il CAD presume resina a filo. [Quote aggiornate](../case/cella-wh-c06-quote.svg); STL non aggiornati. |

| File | Pezzo | Supporti | Note |
|---|---|---|---|
| `*-prova.stl` | pezzi di prova (coda con le USB, interruttore) | come il pezzo vero | **stampa questo per primo**, in PLA |
| `*-base.stl` | fondo con perni e viti | no | |
| `*-deck.stl` | piano interno con le tasche | no | |
| `*-rondelle.stl` | piastrina a due fori | no | strati da 0,127 o 0,254 (F170) |
| `*-lid.stl` | coperchio | sì, solo dal piatto, dentro (organici) | apertura sul piatto |

**Stratasys F170 (GrabCAD Print):** ABS-M30 o ASA, riempimento Solid, supporti QSR (solubili).

| Pezzo | Strato |
|---|---|
| prova, base, piano | 0,254 |
| coperchio (chiaro, per vedere i LED) | 0,178 o 0,127 |
| piastrina rondelle | 0,127 o 0,254 |

Viti: 4 × M2×12 autofilettanti a testa svasata. Altre stampanti: `case/stampa/prusaslicer-petg.ini` (verifica fatta con PrusaSlicer).
