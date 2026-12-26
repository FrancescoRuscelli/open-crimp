# Piano · 30 concetti di scocca per la cella WH-C100

**Stato:** piano fatto; **schede rapide dei 30 concetti disegnate** (via dell’utente): [`case/concetti/index.html`](../case/concetti/index.html), generate da `case/concetti/genera.py` (sottogoal 3–5 fatti in forma rapida; il controllo di coerenza è nel generatore: sovrapposizioni tra parti, parti dentro la scocca, antenna→metallo, ADS1220→uscita fili). Completa [brainstorming-whc100-scocca.md](brainstorming-whc100-scocca.md), che contiene le misure da prendere e le prove sul kit BX.

## Domanda e vincoli

“Nel frattempo pensa a 30 modelli diversi di scocca, molto diversi tra loro nel design, e fai dei mockup. Poi ti darò le specifiche.”

- **Cella:** WH-C100, 150 kg, confermato dall’utente. Geometria **presunta**, da `crimpdeq-case` e da verificare col calibro:
  - piastra 80 × 40 × 4 mm;
  - occhielli Ø17 a 6 mm dalle estremità, con centri a x = 14,5 e 65,5, cioè a **51 mm** l’uno dall’altro, e anello interno Ø13,9;
  - tacche Ø6 sui bordi a x = 20 e 60;
  - copertura estensimetri 14 × 21 × 2,5 **sotto** la piastra, spostata di 4,3 mm verso il lato dei fili, che escono da −Y.
- **Elettronica da riusare:**
  - SuperMini 22,52 × 18 × 1: USB-C che sporge 1,9 mm, antenna sul capo opposto;
  - ADS1220 20 × 22: va sopra l’uscita dei fili della cella;
  - TP4056 28 × 17,3: USB-C che sporge ~1,0 mm;
  - LiPo 102530 32 × 25 × 10, da non comprimere;
  - KCD11 (scelta attuale) o slitta SS12D00G3;
  - 1N5817;
  - filtro opzionale 12,7 × 12,7 mm.
- **Regola 1:** la forza passa **solo nel metallo**. Niente plastica che colleghi i due occhielli, niente pressione sugli estensimetri. Fuori dalla zona |x| < 17 mm dal centro, oppure flottante con gioco verificato.
- **Regola 2:** antenna con **15 mm liberi** da metallo, moschettone, foglio della batteria e fili della cella.
- **Uso:** appesa tra trave e moschettone, oppure in un blocco da trazione; nello zaino; magnesite; cadute occasionali. Non per sostenere persone.
- **Stampa:** FDM (PLA/PETG/ASA) e F170 (ABS-M30/ASA, ±0,2 mm). Budget basso. Più di 80 campioni/s (fino a 1000).

## Fonti verificate

- **[crimpdeq-case `dimensions.scad`](https://github.com/crimpdeq/crimpdeq-case)**, sul clone:
  - quote della cella elencate sopra;
  - piastra flottante su 4 pattini, colonnine nelle tacche con 0,1 mm di gioco radiale;
  - coperchio a 0,6 mm dalla piastra; batteria appoggiata e non premuta;
  - occhielli in fessure a U con 2,5 mm di aria attorno a un moschettone da 12 mm.
- **Quale cella usa la Crimpdeq.** Le fonti Crimpdeq stesse **non concordano**:
  - il [README del firmware](https://github.com/crimpdeq/crimpdeq-firmware) dice WH-C100 (1500 N);
  - la [guida di montaggio](https://book.crimpdeq.com/assembly/crimpdeq/) dice “**WH-C07**, o una cella compatibile di dimensioni simili”.

  Probabilmente le due bilance montano la stessa piastra: [BigBanger](https://github.com/FilMarini/bigbanger) supporta entrambe, ma con costanti di scala diverse. **La geometria va comunque misurata.**
- **[crimpdeq-pcb#38](https://github.com/crimpdeq/crimpdeq-pcb/issues/38):** cura dei picchi con 22 pF + 1 nF C0G e ferriti su S+/S−. Verificato nel piano precedente.
- **Riportate dai ricercatori, non verificate da me:**
  - [Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html): 15 mm liberi attorno all’antenna;
  - [CNX](https://www.cnx-software.com/2025/04/09/antenna-hack-more-than-doubles-the-range-of-cheap-esp32-c3-usb-c-boards/) ed [Elektor](https://www.elektormagazine.com/labs/esp32-c3-supermini-antenna-mod): un filo da 31 mm come antenna più che raddoppia la portata della SuperMini;
  - [tensr](https://tensr.fitness/shop/tindeq-compatible-wh-sensor/): WH-C100 nella scocca originale, con ESP32-C3 a 80 Hz e ancoraggio in acciaio;
  - [Frozen Greg](https://frozengreg.com/budget-load-cell/): nella WH-C100 il display è incollato a una sola estremità;
  - [Frez Dyno](https://shop.frez.app/products/frez-dyno): 80 × 57 mm, “formato carta di credito”, 250 Hz;
  - Crimpdeq v4.1.0: scocca da 87 × 50,5 × 26,3 mm (riportato da Opus, non trovato nelle note di rilascio);
  - [Stratasys F170](https://www.stratasys.com/siteassets/3d-printers/printer-catalog/fdm-printers/f123-series-printers/brochures/stratasys-F170-spec-sheet-0625a.pdf?v=49e93a): ±0,20 mm, oppure ±0,002 mm/mm se maggiore.

## Confronto tra i due ricercatori

Entrambi hanno prodotto 30 concetti in 6–7 famiglie.

**D’accordo su:**
- le due regole (solo metallo, antenna libera);
- la **capsula flottante tipo Crimpdeq** e il **sidecar** (elettronica di fianco alla piastra) nella rosa;
- un **pod a cavo** come **banco di diagnosi**: elettronica lontana, ADS1220 sulla cella. Separa la causa meccanica dello zero da quella radio dei picchi;
- prima misurare;
- stile dei mockup: una tavola per concetto, vista dall’alto, laterale e sezione, colori fissi, avvisi.

**In disaccordo su:**
- **Rosa.**
  - *Opus*: Hex Float, Card, Half-Cap v2, Side-car, Cartridge.
  - *Sol*: Skis, Sidecar, Float capsule, Dry vault, Remote radio.
- **Cella della Crimpdeq.** Sol dice WH-C07, Opus WH-C100. **Hanno ragione entrambi**: le fonti Crimpdeq dicono tutte e due le cose.
- **Contatto col moschettone.** Solo Opus segnala che, nelle scocche intere, il moschettone che preme sulle pareti della fessura spinge la scocca sulla piastra. Si risolve con fessure larghe e paraurti.
- **Ingombri delle varianti di fianco.** Sol stima 80–93 mm di larghezza, Opus circa 78. Sono stime; le dimensioni vere usciranno dai mockup.

## I concetti (30 dai ricercatori, 2 tolti, più 4 tuoi)

L × W × H in mm, stime grezze. Tra parentesi la fonte: O = Opus, S = Sol, con il loro numero.

| # | Nome | Idea | Cella tenuta da | Elettronica | Apertura | Misura | Pro / rischio |
|---|---|---|---|---|---|---|---|
| **A · Scocca intera, cella flottante** |
| 1 | Capsula flottante (O1, S6) | erede Crimpdeq; batteria sulla faccia nuda; piano con le schede sopra; occhielli in fessure a U | 4 pattini + colonnine nelle 4 tacche con gioco 0,1 | ADS1220 sopra l’uscita dei fili; antenna che sporge oltre il bordo +Y | 4 viti svasate nelle colonnine | ~88 × 52 × 27 | metodo provato / il moschettone può premere sulle fessure |
| 2 | Carta piatta (O2) | tipo Frez: batteria **di fianco** alla piastra, tutto su un piano | pattini; una coppia di tacche guida, l’altra libera | antenna nell’angolo lontano dal lato batteria | 4 viti o bordo a scatto | ~95 × 78 × 15 | piatta, da tasca; niente batteria sulla piastra / larga, coperchio ampio che flette |
| 3 | Ciottolo (O4) | guscio ovale arrotondato senza spigoli | flottante | antenna nella bombatura +Y | baionetta ¼ di giro o 2 viti | ~100 × 62 × 24 | cadute, zaino, mano / fessure grandi fanno entrare la magnesite |
| 4 | Tubo (O5) | tubo Ø52 coassiale alla piastra, tappi filettati con fessure | guide interne | antenna a metà lunghezza, in alto (le estremità hanno il moschettone) | tappi a vite | ~110 × Ø52 | ideale per corda e carrucole; chiuso / antenna a ≤14 mm dalla piastra |
| 5 | Monoscocca a tunnel (S28) | corpo unico con due tunnel a U per i moschettoni, botola sotto | inserto scorrevole, fissato a un’estremità | antenna alta nel colmo +Y | botola imperdibile | ~93 × 82 × 33 | poche giunzioni (polvere) / richiede F170 con supporti solubili |
| 6 | Tonda a baionetta (O22, S9) | disco Ø90 a coperchio girevole | flottante | antenna sul bordo +Y | ¼ di giro | ~Ø90 × 30 | giunzione chiusa / orientamento delle fessure, tolleranze |
| **B · Pod fissato a un’estremità (famiglia Open-Crimp)** |
| 7 | Mezza calotta v2 (O6) | kit BX evoluto: pod stretto sulla coppia di tacche a x = 20, guscio rigido sopra estensimetri e metà libera con **≥1 mm** di aria | rondella solo a x = 20 | ADS1220 sull’uscita fili; antenna oltre il bordo −Y | 4 M2 svasate | ~69 × 57 × 24 | riusa CAD, controlli e pezzo di prova / da dimostrare che lo zero torna |
| ~~8~~ | ~~Sella a scatto (O7)~~ **tolta: sta sull’occhiello −X e copre il foro** | C che si aggancia sull’estremità, perni nelle tacche, elettronica sul dorso | scatto a x = 20 | antenna a sbalzo oltre l’estremità, di lato all’occhiello | senza attrezzi | ~50 × 46 × 22 | minuscola, senza viti / lo scatto si affatica, estensimetri scoperti |
| 9 | Sidecar (O8, S3) | pod lungo il bordo lungo, attaccato a una sola tacca; piastra tutta libera | una tacca + manicotto | tutta l’elettronica fuori dalla piastra; antenna a ≥25 mm dal metallo | 2 viti | ~82 × 80 × 15–23 | la radio migliore in un pezzo solo; sottile / asimmetrica, leva su una tacca |
| 10 | Pinna / periscopio (O9, S2, S5) | pod con pinna verticale da ~25 mm che regge la SuperMini in piedi | estremità fissa | antenna in cima, ~25 mm sopra la piastra | 2 viti | ~80 × 50 × 40–59 | grande margine radio / si impiglia nello zaino, sbilanciata |
| ~~11~~ | ~~Pod gemelli (O10)~~ **tolta: i pod coprono gli occhielli** | batteria su un’estremità, elettronica sull’altra, **nessuna plastica** tra i due, solo un’ansa di fili | ognuno sulla propria coppia di tacche | antenna al capo, fuori asse | 2 viti ciascuno | 2 pod piccoli | bilanciata / ansa esposta alla magnesite |
| 12 | Sci (S1) | due pattini piatti ai lati, vita stretta da 32 mm sopra la piastra, occhielli scoperti | scarpette solo a x = 20 | ADS1220 e TP4056 sul pattino −Y, antenna in fondo al +Y | 4 M2 | ~80 × 83 × 22 | bassa, semplice / la vita stretta flette |
| 13 | Chiglia (S4) | sezione a barca: tetto sottile, chiglia a V sotto che protegge | estremità fissa | ADS1220 sotto il bordo −Y; antenna su un braccio +Y | slitta sotto con vite | ~80 × 81 × 31 | fondo sacrificabile / trattiene sporco sotto |
| **C · Protezione e accesso** |
| 14 | Gabbia anti-urto (S7) | binari aperti attorno alle estremità, costole da 4 mm sostituibili, “mattone” elettronico al centro | culla fissata a un’estremità | antenna sul bordo esterno | mattone a perno | ~97 × 87 × 31 | urti, ricambi / costole aperte, magnesite |
| 15 | Lunchbox incernierata (S8, O20) | coperchio che si apre a ≥90° con cerniera e un gancio | sede a un’estremità | antenna nell’angolo +Y della base | cerniera + gancio | ~94 × 82 × 33 | si apre al volo / gancio e cerniera si usurano |
| 16 | Torta a strati (O29, S10) | lastre piatte da 2–3 mm con tasche, impilate e imbullonate | bulloni a un’estremità | antenna su uno strato sporgente | bulloni passanti | ~92 × 82 × 28 | nessun supporto, si itera in fretta; anche taglio laser / molte giunzioni |
| 17 | Paraurti TPU (O18, S14) | telaio rigido (1 o 7) + angoli e testate in TPU agganciati solo alla scocca | come la base | come la base | come la base | +4 mm | cadute; bordi delle fessure imbottiti / più pezzi |
| 18 | Stivale in TPU (S11, O15) | pelle elastica sopra un pod rigido | culla rigida interna; la pelle **non** deve stringere la piastra | antenna sotto la pelle | si sfila | ~85 × 80 × 32 | presa, silenziosa / ⚠ se stringe le due metà |
| 19 | Cassaforte asciutta (S12) | scatola con guarnizione accanto alla piastra; occhielli fuori dal volume chiuso | flangia a un’estremità; ansa dei fili tramite membrana | antenna nell’angolo libero; USB dati dietro il coperchio | 4 viti + battute di compressione | ~86 × 84 × 35 | magnesite / tiro sulla membrana, calore in carica; nessuna promessa IP |
| 20 | Coperchio magnetico (O21) | coperchio tenuto da 4 magneti Ø6 × 2 | flottante | magneti a ≥15 mm dall’antenna | si stacca | ~88 × 52 × 27 | si apre all’istante / trucioli di ferro, coperchio perso cadendo |
| 21 | Conchiglia con O-ring (O17) | due metà strette da 2 O-ring in silicone | flottante, con battute che fermano i gusci prima della piastra | come la 1 | si sfilano gli O-ring | S/M | senza attrezzi / precarico degli O-ring |
| **D · Elettronica modulare o staccata** |
| 22 | Pod a cavo (O11, S17) | sulla cella solo guscio degli estensimetri + ADS1220; 15–30 cm di cavo digitale verso un pod in tasca | guscio su una coppia di tacche | antenna lontanissima; fili analogici cortissimi | pod a 2 viti | testa ~80 × 49 × 18 + pod | **la radio migliore; banco di diagnosi** / cavo che si impiglia, SPI sul cavo |
| 23 | Cartuccia (O19, S19) | cassetto estraibile con SuperMini, TP4056 e batteria; supporto sulla cella con ADS1220 e connettore a 7 poli (SCLK, DIN, DOUT, CS, DRDY, 3V3, GND; 6 se CS è fisso) | supporto su una coppia di tacche | ADS1220 fisso all’uscita fili; antenna sul bordo esterno del cassetto | cassetto a scatto (il repo ha già una slitta) | ~84 × 80–92 × 26 | stessa elettronica per WH-C100 e WH-C06; si ripara / rumore del connettore |
| 24 | Mattone batteria (S20) | pacco batteria + carica staccabile, 41 × 33 × 20 | dorsale a un’estremità | caricatore nel mattone, che si ricarica anche staccato | contatti + gancio | ~86 × 81 × 36 | ricambio al volo / contatti |
| 25 | Duplex (S18) | due vani sovrapposti: sopra la piastra e la radio, sotto la batteria con sportello | forcella a un’estremità | antenna in alto +Y; batteria raggiungibile da sotto | sportello + viti | ~85 × 79 × 36 | batteria senza toccare la cella / più spessa |
| **E · Integrata nell’uso** |
| 26 | Blocco da trazione (O24, S21) | la scocca è anche un blocco da 20 mm o da pinza, con un pod in una nicchia | pod a un’estremità; la forza passa da **bullone o fettuccia d’acciaio** verso l’occhiello | antenna lontano dalla mano | viti | ~110 × 75 × 45 | un attrezzo per i no-hang / ⚠ plastica nella catena di carico: va evitata |
| 27 | Stazione a muro (O13, S22) | scatola dell’elettronica fissa al muro o alla trave; la cella si collega con un connettore | coperchio sull’ADS1220 a un’estremità | antenna in una scatola lontana | viti | pod + base ~140 × 95 × 45 | casa; cambio cella rapido / non si porta in giro |
| 28 | Fodero in tessuto (S25) | fodero imbottito con visiera rigida sugli estensimetri | visiera su un’estremità; niente cinghie tra gli occhielli | antenna sul rinforzo esterno | velcro | ~89 × 88 × 30 | silenziosa nello zaino / trattiene magnesite |
| **F · Riuso e fabbricazione diversa** |
| 29 | Scocca originale (O27/28, S13) | guscio WH-C100 di fabbrica; vassoio stampato al posto di pile e display, o modulo “zainetto” sul retro | interfaccia di fabbrica | ⚠ l’antenna rischia <10 mm dalla piastra: girarla verso la finestra del display, o metterla nello zainetto | viti originali | ~105 × 85 × 40 | zero CAD della scocca; provata da tensr / non sappiamo se la LiPo ci entra |
| 30 | Scatola commerciale (S26) | scatola di derivazione elettrica in commercio accanto alla cella, con un adattatore stampato | adattatore a un’estremità | ADS1220 in una gobba all’ingresso fili; antenna in un angolo | coperchio a viti di serie | ~96 × 94 × 38 | pochi pezzi stampati, ricambi economici / grossa |

| **G · I tuoi disegni, portati sulla WH-C100** |
| 31 | Il tuo kit BX + KCD11 (`open-crimp-bx-kcd11.scad`) | onda: gobba su batteria + KCD11, coda con le due USB-C | perni e rondelle alle tacche −X | come oggi; la coda deve stare fuori dalla fessura degli occhielli | 4 M2×14 | ~83 × 68 × 28 | CAD pronto / antenna a ~3 mm dal bordo della piastra (lo stesso difetto di oggi) |
| 32 | Il tuo slitta + filtro (`open-crimp-slitta.scad`, `open-crimp-wh-c06.scad`) | come la 31, levetta incassata nel fianco, filtro sotto l’ADS1220 | come la 31 | ADS1220 rialzato sul filtro | 4 M2 | ~83 × 70 × 27 | non si accende nello zaino / antenna come la 31 |
| 33 | Il tuo sottile (`open-crimp-sottile.scad`) | LiPo piatta 602535, scatola quasi piatta | come la 31 | niente filtro | 4 M2 | ~83 × 70 × 19 | la più bassa dei tuoi / 500 mAh, antenna come la 31 |
| 34 | I tuoi studi di forma (`mockups.scad`, `capsula-fume.scad`) | fascia stretta attorno al centro della piastra, tra gli occhielli; profili A/B/C | allungata fino alle tacche −X | batteria al centro, SuperMini in alto | 2 metà | ~80 × 90 × 30 | occhielli del tutto liberi / la fascia non deve toccare gli estensimetri, antenna a ~12 mm |

**Occhielli:** tutte le scocche hanno le **fessure a U** degli occhielli (2,5 mm d’aria attorno al foro Ø17, aperte verso l’estremità); nessuna scocca e nessuna scheda entra nella fessura. Per questo la batteria sulla piastra è girata di 90° (25 mm lungo la cella, 32 di traverso): 32 mm non stanno tra le due fessure. Il controllo è `controlla()` in `case/concetti/genera.py`.

**Scartati perché doppioni o deboli:**
- di **Opus**: Spine, Coated Bare, Shrink Burrito, Slide Sleeve, Pulley Bullet (assorbita nella 4), Strap Frame, Potted Monolith;
- di **Sol**: Encapsulated analog, Split islands (simile all’11), Floor puck, Bench cradle, Vase skin, Metal tile + radio horn, Fold-flat carton.

Diversi sono violazioni o finiture e non architetture: guaine ristrette, colata di resina sulla cella, lamiera vicino all’antenna.

**Avvisi:**
- **Solo metallo:**
  - 18 (pelle), 21 (O-ring) e 28 (tessuto): non devono stringere né collegare le due metà;
  - 26: la plastica non deve stare nella catena di carico;
  - 1, 3, 4 e 6: fessure larghe, per non spingere la scocca contro la piastra.
- **Antenna:**
  - 1, 4, 7 e 29: antenna a 10–14 mm dalla piastra, quindi da far sporgere oltre il bordo, oppure filo da 31 mm;
  - 20: magneti a ≥15 mm dall’antenna;
  - 22, 23 e 27: l’ADS1220 resta sulla cella, nel cavo passa solo il digitale.

## Raccomandazione

**Rosa di 5 + 1.** Unisce le due proposte e si appoggia alle fonti:

1. **#1 Capsula flottante:** metodo provato su questa cella dalla Crimpdeq. È il riferimento.
2. **#7 Mezza calotta v2:** riusa tutto il nostro CAD e i controlli; il gioco di 1 mm sul lato libero mette alla prova direttamente l’ipotesi dello zero.
3. **#9 Sidecar:** la radio migliore in un pezzo solo.
4. **#2 Carta piatta:** la più sottile; la batteria non pesa sulla piastra.
5. **#23 Cartuccia:** stessa elettronica per WH-C100 e WH-C06, riparabile.
6. **#22 Pod a cavo**, come **banco di diagnosi** prima di scegliere. Separa la causa meccanica dello zero da quella radio.

**Mockup su due livelli, per non perdere ore su concetti che le specifiche escluderanno:**
- **schede rapide per tutti e 30**: vista dall’alto, laterale e sezione schematica, con le quote principali;
- **tavole complete solo per la rosa**.

## Stile dei mockup (uguale per tutti)

- **Riferimento:** origine al centro della piastra, X lungo la cella, −Y verso l’uscita dei fili, z = 0 faccia inferiore della piastra. Scala 1:1 con barra da 10 mm.
- **Scheda rapida:**
  - vista dall’alto, vista laterale da −Y e sezione A-A a x = 0 attraverso gli estensimetri;
  - blocco titolo con numero, famiglia, nome, L × W × H, apertura, materiale;
  - avvisi CARICO / RADIO / FILI (✓/⚠).
- **Tavola completa** (A4 orizzontale), in più:
  - vista di testa;
  - sezione B-B lungo l’asse;
  - piccola isometria;
  - dettagli 2:1 della faccia USB e dei giochi.
- **Colori fissi:**
  - cella grigia, copertura degli estensimetri gialla, fili della cella arancio;
  - schede: SuperMini blu, ADS1220 viola, TP4056 rosso, LiPo arancio chiaro;
  - **zona antenna 15 mm tratteggiata azzurra**;
  - percorso della forza: freccia verde;
  - contatto fisso ▲; contatto flottante ○ con il gioco;
  - ingombro del moschettone: tratteggio rosso.
- Quote sempre disegnate sull’immagine: L, W, H, parete, distanza antenna→metallo, distanza ADS1220→uscita fili, gioco sul lato libero.

## Domande per le specifiche

1. Cosa conta di più: volume minimo, la più **piatta** o la più **stretta**? Limiti massimi di L, W, H?
2. Uso: moschettone, solo cordino, blocco da trazione, carrucola?
3. Zaino senza custodia? Da che altezza può cadere?
4. Magnesite: quanto deve essere chiusa? Apertura senza attrezzi?
5. Quanto spesso la apri? Il tasto BOOT deve essere raggiungibile? Batteria sostituibile?
6. Stampante e materiale: FDM (quale), F170, o entrambe?
7. Un pezzo solo o più pezzi? Accetti O-ring, magneti, inserti filettati?
8. Solo WH-C100, o la stessa elettronica deve servire anche la WH-C06?
9. Portata Bluetooth e frequenza: 1000 Hz richiede più margine radio. Va bene il filo da 31 mm sull’antenna?
10. LED, interruttore (KCD11 o slitta), una o due USB-C?
11. Quanto vuoi spendere per esemplare, e quanti esemplari?
12. Deve servire anche come blocco o presa in mano (#26)?

## Risposte dell’utente (sottogoal 6)

1. Piccola, piatta e stretta: non grossa, comoda da portare.
2. Cordino, moschettone, carrucola: un po’ per tutto → occhielli liberi da tutti i lati, forme arrotondate.
3. Resistente e compatta, sempre nello zaino; niente pezzi appesi a fili (il pod a cavo è scomodo).
4. Magnesite sì; si apre con un cacciavite, ma deve restare chiusa e resistente.
5. Da non aprire mai, ma apribile.
6. Stampa: Stratasys F170, ABS-M30/ASA, supporti solubili (come da indicazioni precedenti).
7. Pezzi extra solo se facili da comprare o stampare.
8. Una cella ora, altre due dopo: ogni cella ha la sua elettronica; un disegno comune per tutte è un vantaggio, la cartuccia non serve.
9. Uso vicino al telefono → si può provare potenza BLE ridotta, misurando picchi e tenuta del collegamento sul prototipo.
10. LED da decidere; USB dati da decidere (spiegazione nella risposta).
12. Da chiarire: “presa in mano” = usare la scocca stessa come blocco da stringere con le dita.

**Esclusi dalle risposte:**
- 22 Pod a cavo e 27 Stazione a muro: cavi, postazione fissa;
- 26 Blocco, 28 Fodero, 29 Scocca originale, 30 Scatola da negozio: grandi o non robusti;
- 10 Pinna e 14 Gabbia: si impigliano;
- 15 Lunchbox, 20 Magneti, 21 O-ring: pensati per aprire spesso;
- 23 Cartuccia e 24 Mattone: connettori non necessari;
- 12 Sci, 13 Chiglia, 16 Torta: giunzioni aperte alla magnesite;
- 25 Duplex: alta.

**Rosa proposta:**
- **01 Capsula flottante**: riferimento provato;
- **02 Carta piatta**: la più piatta;
- **03 Ciottolo**: comoda in tasca, senza spigoli;
- **05 Monoscocca a tunnel**: chiusa, poche giunzioni, sfrutta i supporti solubili della F170;
- **07 Mezza calotta v2**: riusa il CAD.

**Aggiunta dopo (35 Impilata, 88 × 50 × 32):** larga come la Crimpdeq; ADS1220 sotto la piastra, LiPo sopra, SuperMini e TP4056 su un piano in cima; antenna a circa 12 mm dalla piastra da verificare su prototipo. [Prova di potenza BLE variabile](../firmware/radio-test/README.md): 9/6/3/0 dBm; non sostituisce la verifica della geometria d’antenna. LiPo piatta → H circa 28.

**Confermata dall’utente (+ una separabile, la più stabile: 23 Cartuccia con coda di rondine, 2 viti e JST-PH 7 poli con aggancio).** Tavole: [`case/concetti/tavole/index.html`](../case/concetti/tavole/index.html) (01b, 02b, 03b, 05b, 07b, 23b), generate da `case/concetti/tavole.py`.

Varianti da applicare a tutte:
- una sola USB-C esterna (carica), la USB dati della SuperMini interna;
- LiPo piatta 602535 come opzione per abbassare;
- potenza BLE ridotta come prova contro i picchi, non come giustificazione per ridurre lo spazio attorno all’antenna.

## Sottogoal in ordine

1. **Conferma della forma della cella.**
   - *Risultato:* sì/no a “piastra ~80 × 40 con due occhielli e 4 tacche”, più una foto con righello; poi le quote complete del piano WH-C100, sottogoal 2.
   - *Verifica:* le quote presunte sono segnate come “confermate” o “da correggere”.
2. **Ingombri comuni.**
   - *Risultato:* `case/concetti/ingombri.md`, con una scheda per cella, 7 parti, connettore del cavo USB 12,85 × 7,0 e zona antenna da 15 mm.
   - *Verifica:* ogni valore rimanda a una misura o a un datasheet.
3. **Modello di scheda.**
   - *Prerequisito:* 2.
   - *Risultato:* disegnare la #1 come scheda rapida (`case/concetti/01.png`).
   - *Verifica:* l’utente approva viste, colori e legenda.
4. **30 schede rapide.**
   - *Prerequisito:* 3.
   - *Risultato:* `case/concetti/01.png`…`30.png` più un indice `case/concetti/index.html` con le miniature.
   - *Verifica:* 30/30 presenti; ognuna mostra 51 mm tra gli occhielli, tacche a ±20, gioco sul lato libero (≥1 mm, oppure flottante 0,1/0,6), distanza antenna→metallo e avvisi compilati; nessuna coppia uguale nel meccanismo.
5. **Controllo di coerenza.**
   - *Risultato:* tabella generata da uno script che legge gli stessi numeri delle schede.
   - *Verifica:*
     - ingombro ≥ parti;
     - nessun contatto a |x| < 17 se non flottante;
     - ADS1220 a ≤15 mm dall’uscita fili;
     - zona antenna senza metallo e senza fili della cella.

     Tutto passa, oppure è segnalato sulla scheda.
6. **Specifiche → punteggio → rosa definitiva.**
   - *Prerequisito:* risposte alle 12 domande.
   - *Risultato:* tabella dei pesi e punteggi in questo file.
   - *Verifica:* l’utente conferma i 5.
7. **Tavole complete della rosa.**
   - *Risultato:* `case/concetti/tavole/NN.png` (A4, 6 viste).
   - *Verifica:* tutte le quote sulle immagini; l’utente sceglie **una** scocca.
8. **CAD, pezzo di prova e prove.** Seguono i sottogoal 5–7 di [brainstorming-whc100-scocca.md](brainstorming-whc100-scocca.md).
   - *Verifica:*
     - controlli `check_*` vuoti;
     - USB-C a filo ±0,3 mm;
     - zero che torna uguale a scocca aperta e chiusa;
     - picchi a batteria e a scocca chiusa ≤ quelli su USB a scocca aperta.

## Domande aperte

- La piastra è davvero 80 × 40 × 4? WH-C100 e WH-C07 hanno la stessa piastra?
- Lo zero che si sposta nel kit BX dipende dalla scocca? Lo dice la prova del piano WH-C100, sottogoal 1.
- Il filo da 31 mm sull’antenna è accettabile? Cambia la scelta tra le scocche “radio” (9, 10, 22) e quelle compatte.
