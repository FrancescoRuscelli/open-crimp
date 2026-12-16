# Revisione della scatola (bilancia gru) e alternative

Riferimento: `case/open-crimp-slitta.scad` (versione con slitta), stesse correzioni anche in `open-crimp.scad` (KCD11)
e `open-crimp-wh-c06.scad`. Controlli automatici in ogni file:

| `part=` | Cosa verifica | Deve risultare |
|---|---|---|
| `"check"` | scatola, piano e rondelle contro componenti, fili e cella (scatola chiusa) | vuoto |
| `"check_fili"` | fili contro componenti e cella | vuoto |
| `"check_montaggio"` | il coperchio si cala dall'alto senza urtare niente | vuoto |
| `"check_pezzi"` | base, piano, rondelle e coperchio non si compenetrano (e la vite passa) | vuoto |

## Verifica di stampa (spessori e slicer)

**Spessori:** `python3 case/check_spessori.py <pezzo>.stl` taglia ogni pezzo a fette lungo Z, X e Y e segnala pareti sotto
~0,76 mm (meno di due passate da 0,4) e pelli sotto 0,6 mm (meno di tre strati). Corretti: battute alte dell'ADS1220 portate
a 1,2 mm; colonne delle viti nella base aperte a C verso la cella (restavano 0,5 mm attorno al foro passante); piastrina delle
rondelle aperta a U verso la parete (restavano 0,6 mm); nicchia della slitta aperta fino al bordo del coperchio (restava una
striscia di 0,45 mm). Segnalazioni rimaste, tutte volute o innocue:

| Dove | Cosa | Perché va bene |
|---|---|---|
| coperchio, sopra i LED | pelle 0,4 mm | è la finestrella: la luce passa |
| coperchio, scritte "open-crimp" e "DATA" | tratti sottili tra le lettere | estetica, incise 0,4 mm |
| base, cima del bordino di centraggio | 0,4 mm sullo smusso d'invito | l'invito per il coperchio |
| base, attorno alla testa svasata (4 viti) | primo strato largo ~0,5 mm verso l'esterno | la testa sta a filo: avvitare a mano e fermarsi a filo |
| piano, sotto la SuperMini | rialzo da 0,2 mm (uno strato) | porta le due prese alla stessa quota |
| piastrina delle rondelle | spessa 0,5 mm | voluto: strati da 0,127 o 0,254 (F170) |
| WH-C06: piano sopra la scanalatura della piattina | 0,5 mm su 3,2 mm di luce | ponte corto, stampabile; verificare lo spessore della piattina vera |

**Slicer:** PrusaSlicer 2.8.1 da riga di comando, impostazioni in `case/stampa/prusaslicer-petg.ini` (strato 0,2, 5 perimetri,
5 strati sopra/sotto, 20% gyroid, PETG). Corretti: il piano chiedeva supporti dove rialzi e battute passavano sopra i fori delle
spine e del passaggio dei fili (ora i fori attraversano tutto), sotto la torretta della slitta (sporgeva 0,3 mm dal bordo) e sotto
il dentino +Y dell'ADS1220 (sporgeva 0,4). Risultato:

| Pezzo | Supporti | Tempo | PETG |
|---|---|---|---|
| base | nessuno | ~1 h 40 | ~14,5 g |
| piano | nessuno (WH-C06: un ponte di 3 mm sulla scanalatura, lo slicer lo stampa anche senza) | ~1 h | ~7 g |
| coperchio | sì, solo dal piatto, organici, dentro | ~2 h 25 – 2 h 30 | ~21–23 g |
| piastrina rondelle | nessuno; sulla F170 strati da 0,127 (4) o 0,254 (2): ~0,51 mm | <1 min | <0,1 g |

Stime per una stampante generica: tempi e grammi cambiano con la macchina. La verifica dice che i pezzi si stampano; non dice
se i giochi da 0,2 mm tornano sulla tua stampante: per quello c'è il pezzo di prova.

## Pareti più spesse e rinforzi (stampa su Stratasys F170)

- **Pareti di base e coperchio 2,5 mm** (prima 2): scatola 69 × 57 mm, alta 21,2 → 15,7 (sottile 72 × 57 × 17,2; WH-C06 22,2).
  La parete interna e la cella restano dove erano: cresce solo verso fuori (il foro del cordino resta a 1,5 mm dalla scatola).
- **Piano 1,5 mm** (prima 1): con batteria e spugna sopra si fletteva, a stima, ~0,6 mm, e sotto ci sono 0,5 mm fino alla cella
  proprio sulla zona dei sensori. Con 1,5 la stima scende a ~0,2 mm. Da verificare con la prova del peso noto a scatola chiusa.
- **Rinforzi locali:** raggio dello spigolo sopra le USB 1,2 (prima 2): più plastica sopra le prese, dove il cavo fa leva;
  torrette delle viti Ø4 (prima 3,4) e più alte; **viti M2×12** (prima M2×10): ~5,5 mm di presa nella torretta.
- **KCD11:** dietro il foro la parete torna a 2 mm (tasca da dentro, bordino interrotto lì): le alette a scatto sono fatte
  per pannelli sottili. Da provare sul pezzo di prova.
- **Batteria:** 0,5 mm di gioco voluto verso −X (la LiPo è 32 ± 0,5 mm). Se è più corta, una striscia di spugna in fondo alla tasca.
- **Stratasys F170:** si usa GrabCAD Print (l'ini di PrusaSlicer serve solo come verifica). ABS-M30 o ASA, riempimento "Solid",
  supporti QSR solubili per il coperchio. Strati: 0,254 per base, piano e prova; 0,178 o 0,127 per il coperchio (pelli dei LED
  da 0,4); 0,127 o 0,254 per la piastrina. Tolleranza dichiarata ~±0,2 mm, come i giochi: **prima il pezzo di prova**.

## Revisione del fissaggio

- Su tutte e quattro le varianti, SuperMini e TP4056 hanno ora fermi laterali dietro le prese e tamponi superiori. Il `coupon` include anche questi fermi: va provato con schede e cavi veri.
- ADS1220: appoggi sui due lati e tamponi sopra gli appoggi, per non far leva sulla scheda. Varianti a slitta: battute aggiunte sul corpo dell’interruttore e alle estremità della basetta filtro dove presente.
- La giunzione del guscio è stata alzata al piano interno per eliminare il tratto di parete sospeso sopra le fessure della cella. `part="rondelle"` ora esporta **una piastrina a due fori**, non due anelli separati.
- `python3 case/check_vincoli.py case/open-crimp.scad` (OpenSCAD, NumPy e manifold3d) stima il gioco con traslazioni e rotazioni campionate. Non modella le clip elastiche del KCD11 né la flessione della piastra: la tenuta dell’interruttore, la rigidità del piano, il percorso dei fili WH-C06 e l’assenza di contatto sotto carico restano prove fisiche. Verificare anche la profondità di presa delle viti dopo l’aumento della quota di giunzione.

## 1. Problemi trovati e corretti

| # | Problema | Conseguenza | Correzione |
|---|---|---|---|
| 1 | Prese USB-C e levetta della slitta entravano nella parete del coperchio, sotto c'era una striscia di parete | **il coperchio non si poteva chiudere** | aperture a U aperte verso il bordo del coperchio (come Crimpdeq); il piano ha un **dente sotto ogni presa** che chiude la U e regge la presa quando infili il cavo; nuovo controllo `check_montaggio` (sulla versione vecchia trova il problema) |
| 2 | Torrette delle viti Ø3,4 con preforo Ø1,6: 0,9 mm di plastica; colonne nella base con 0,5 mm attorno al foro passante | la vite autofilettante può spaccarle | torrette e colonne allungate lungo la parete (3,4 × 7): 1,8 mm attorno al foro lungo la parete |
| 3 | Piastra libera di muoversi in verticale (0,2–0,5 mm) | ticchettio, usura | **rondelle** stampate (Ø9, tagliate a filo parete: una metallica da 10 mm non entra) attorno ai perni: il piano le preme e stringe la piastra contro le spalle dei perni, solo al lato fisso (come vite + rondella della scocca originale) |
| 4 | Anelli sotto il piano (prima versione della 3) | piano non stampabile senza supporti | rondelle come pezzo a parte (`part="rondelle"`) |
| 5 | Finestra del LED sopra il centro della SuperMini | non c'è un LED utile lì: il firmware non usa il LED blu | spostata sopra il **LED rosso di alimentazione** (spia "acceso"); posizione dal disegno dell'inserzione, da verificare |
| 6 | LED di carica del TP4056 chiusi dentro | mentre carichi non vedi niente | due finestrelle cieche (0,4 mm) sopra i LED di carica; posizione dal disegno dell'inserzione, da verificare |
| 7 | Bordini che reggono il piano: 2,8 mm a sbalzo, spessi 0,5 | in stampa si incurvano | smusso a 45° sotto, dalla parete; restano a 1 mm dal bordo della cella |
| 8 | Bordini della base sopra i fori delle viti, nello stesso spazio delle torrette del coperchio | **la vite non passava e base e coperchio si compenetravano** | bordini interrotti attorno alle viti; nuovo controllo `check_pezzi` (sulla versione precedente trova le 4 compenetrazioni) |
| 9 | Spigoli inferiori arrotondati | i primi strati del raccordo sono a sbalzo vicino al piatto | smusso a 45° sotto (l'analisi automatica degli sbalzi sulla base ora dà zero) |
| 10 | Finestrelle dei LED sulla discesa dell'onda: fondo piatto, superficie inclinata | a x = 17 restavano **0,04 mm** invece di 0,4: si sarebbe bucato | profondità calcolata sul punto più basso sopra il foro |
| 11 | Nicchia della slitta e scanalatura del bordino sovrapposte di 0,1 mm | fessurina che attraversa la parete sotto la levetta | bordino di centraggio interrotto sotto la nicchia |
| 12 | Svasatura della vite (Ø4,2) oltre lo smusso dello spigolo inferiore | sede della testa incompleta per 1,2 mm | attorno alle viti spigolo vivo, senza smusso (si stampa bene) |
| 13 | WH-C06: i fili della cella escono sul lato −Y (foto), l'ADS1220 è sul +Y | i fili non arrivavano | scanalatura sotto il piano che attraversa prima del primo taglio fino al foro accanto all'ADS1220 |
| 14 | Commento «rondelle metalliche 6 × 10 × 0,5» | da 10 mm toccano la parete di testa (spazio fino a 9) | tolto; rondelle solo stampate |
| 15 | Rondelle da 0,5 con strati da 0,2 | lo slicer le fa da 0,4 o 0,6: piastra che balla o piano sollevato | stampa delle rondelle con strati da 0,1 (§6) |
| 16 | Avviso `$sh` sconosciuto aprendo i file | solo rumore nella console | `$sh = false` di default |

Già sistemati prima: componenti appesi col biadesivo → piano con tasche e spugne; chiusura a scatto fuori norma → 4 viti;
precarico rigido sulle USB su un soffitto stampato sui supporti → spugna; antenna vicino all'ADS1220 → spostato a 19,5 mm.

## 2. Da verificare con i pezzi veri (non si risolve a tavolino)

| Cosa | Perché | Come |
|---|---|---|
| Misure delle schede | vengono dalle inserzioni | calibro, poi aggiornare il file e rifare i tre controlli |
| Tacche della cella gru | misurate dalla foto | calibro: le colonnine devono passare senza toccare |
| Spessore reale della batteria | varia fra pezzi e fornitori | misura tasca e batteria; scegli spugna morbida senza forzare la chiusura né comprimere la LiPo |
| Posizione dei LED (PWR e carica) | dal disegno | allineare `led_xy` e `chg_led_dx` |
| WH-C06: punto in cui i fili lasciano la resina | stimato dalla foto (~42 mm dalla punta, lato −Y) | spostare `cw_exit` e `cw_cross_x`; i fili devono stare nella scanalatura del piano |
| Tenuta delle viti | PLA si spana facilmente | preforo 1,6 mm (PLA) o 1,7 (PETG); avvitare a mano, fermarsi a testa a filo; viti M2×12 |
| Allineamento USB | dipende da piano, PCB, tolleranze | sul pezzo di prova (`part="prova"`) con le schede vere |
| Piede d'elefante | il primo strato si allarga | compensazione nello slicer, o carteggiare il bordo del coperchio |

## 3. Cose da sapere (non sono difetti della scatola)

- **LED PWR sempre acceso** quando c'è corrente, anche col firmware in sleep: 2–3 mA, la batteria da 700 mAh si scarica in
  circa 10–14 giorni se lasci l'interruttore acceso. Spegnere sempre; oppure togliere il LED (ma si perde la spia).
- **Senza MAX17048** il firmware non spegne il dispositivo a batteria scarica: interviene solo la protezione del TP4056
  (~2,5 V), che fa male alla batteria. Un modulo MAX17048 su GPIO6/7 lo risolve (il firmware lo supporta già).
- **Si carica solo dalla presa col fulmine** (TP4056). La presa DATA alimenta la SuperMini ma non carica la batteria.
- **Capacità usata**: batteria → diodo (~0,3 V) → regolatore della SuperMini. Sotto circa 3,5 V di batteria la tensione per
  l'ESP32 scende sotto ~3,0 V e si spegne: resta inutilizzato circa il 20–30% della carica. Normale per questo schema.
- **Corrente di carica** del TP4056: 1 A di serie, troppo; resistenza R3 (R_PROG) da 3,3 kΩ → ~0,36 A (passi in [MONTAGGIO.md](../MONTAGGIO.md) fase C).
- **Tasto BOOT** della SuperMini non raggiungibile a scatola chiusa: caricare il firmware prima di chiudere; se serve, 4 viti.
- **Magnesite**: entra dalle aperture (cella, USB, levetta). Normale; ogni tanto soffiare.
- **Moschettoni**: la scatola finisce a 2 mm dal foro, va bene per il cordino, non per un moschettone.
- **Materiale**: PETG per il pezzo definitivo (in auto d'estate il PLA si ammorbidisce: lo dice anche un progetto MakerWorld);
  coperchio chiaro per vedere il LED attraverso 0,4 mm.

## 4. Ordine di montaggio

Passo per passo, con i controlli: [MONTAGGIO.md](../MONTAGGIO.md) fase D.

## 5. Alternative di scatola (ricerca)

| Approccio | Esempi | Pro | Contro | Per noi |
|---|---|---|---|---|
| **Scatola solo al centro**, fori liberi (la nostra) | lennart-goetz/diy_tindeq; MakerWorld 1463876 (WH-C06) | la più piccola; cordino libero | spigoli della piastra scoperti | scelta attuale |
| **Scatola su tutta la piastra**, fori passanti | Crimpdeq (asola a U attorno all'occhiello); MakerWorld 1057578 "WHC06 Reskin" (piatta, gli anelli attraversano) | protegge tutto, bella in mano, si può fissare alle due estremità con gioco | più lunga e larga; il cordino sfrega sulla plastica | se si vuole più protezione |
| **Versione sottile**: batteria più sottile | MakerWorld 1765330 "WH-C06 Slim" (batteria sopra la scheda) | da noi l'altezza la fa la batteria: con una **LiPo 602535** (6 × 25 × 35, 500 mAh, ~10 €, es. Amazon B0CRPG2QZH) la scatola passa da ~19,7 a **~15,5 mm** quasi piatta | +3 mm di lunghezza; 500 mAh invece di 700 (6–12 h di uso); il filtro va spostato da sotto l'ADS1220; il KCD11 non ci sta più | **disegnata**: `case/open-crimp-sottile.scad` → **71 × 56 × 15,7 → 14,2 mm** (controlli vuoti); solo con la slitta |
| **Integrata in un blocco da sospensione** | MakerWorld 3559102 "Flip-Grip" (blocco con tacche e canali per il cordino) | un solo oggetto per allenamento no-hang | prodotto diverso | idea per dopo |
| **Scatola commerciale** | contenitori ABS piccoli (tipo Hammond 1551) | niente stampante | non segue la cella, più grande | solo come ripiego |
| **Guscio morbido in TPU** sopra la scatola | — | assorbe gli urti, grip | più grande, il TPU è difficile da stampare preciso | opzionale |

## 6. Esportare e stampare

In OpenSCAD: in cima al file cambia `part = "...";`, premi **F6** (calcolo completo), poi *File → Export → STL*.
I pezzi escono già orientati per la stampa.

| `part=` | Pezzo | Orientamento | Supporti |
|---|---|---|---|
| `"prova"` | pezzetti di prova (coda, nicchia/finestra interruttore, colonnine) | come escono | come il pezzo vero |
| `"base"` | fondo con perni, colonnine, viti | fondo sul piatto | no |
| `"deck"` | piano interno con tasche | piatto sul piatto | no |
| `"rondelle"` | una piastrina a due fori, spessa 0,5 mm nominali | piatta, **strati da 0,127 o 0,254** sulla F170; verifica lo spessore nello slicer | no |
| `"lid"` | coperchio | apertura sul piatto | **sì, solo dentro** (ad albero, "solo dal piatto": l'interno è aperto verso il piatto); l'esterno resta pulito |

Impostazioni (come Crimpdeq): strato 0,2 mm; 5 perimetri (pareti piene da 2 mm); 5 strati sopra e sotto; riempimento 20%.
PLA per le prove, **PETG** per il definitivo; coperchio di colore chiaro (LED). Ordine consigliato: prima `prova`,
poi controllare sulle schede vere, correggere le quote, rifare i tre controlli, poi il resto.
