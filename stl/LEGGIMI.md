# STL pronti da stampare

Esportati da `case/*.scad` al commit indicato nel log di git. Già orientati per la stampa.
Se modifichi un `.scad`, riesportali (in cima al file `part = "..."`, F6, *File → Export → STL*).

| Cartella | Versione |
|---|---|
| [`open-crimp-bx-kcd11/`](open-crimp-bx-kcd11/) | **BX + KCD11 a bilanciere**, senza filtro. Base e piastrina da 3 mm identiche alla WH-C06; deck e lid dedicati. |
| [`open-crimp-wh-c06/`](open-crimp-wh-c06/) | **BX + linguetta a slitta SS12D00G3**, filtro opzionale. Base e piastrina comuni al kit BX + KCD11. [Foto quotata](../case/cella-wh-c06-quote.png). |

**Altri modelli: non per la piastra BX.**

| Cartella | Versione |
|---|---|
| `open-crimp/` | cella gru 300 kg, interruttore KCD11 |
| `open-crimp-slitta/` | cella gru, interruttore a slitta, posto per il filtro |
| `open-crimp-sottile/` | cella gru, slitta, LiPo 602535 da 6 mm (scatola più bassa) |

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

**Solo BX:** [controlla l'orientamento delle quattro torrette sulla foto](../case/bx-verifica-torrette.jpg): due nel primo taglio e due nel secondo, dal lato opposto. Verifica ripetibile sullo STL: `python case/check_appoggi_bx.py` (ambiente di `check_vincoli.py`). Non usare la vecchia piastrina da 0,5 mm. Misurare il punto più alto della resina con i fili: massimo 2,5 mm sopra il metallo per lasciare 0,5 mm sotto il piano. Verificare a secco, senza serrare se tocca. Viti BX: 4 × M2×14 autofilettanti a testa svasata.

Altre versioni: 4 × M2×12 autofilettanti a testa svasata. Altre stampanti: `case/stampa/prusaslicer-petg.ini` (verifica fatta con PrusaSlicer).
