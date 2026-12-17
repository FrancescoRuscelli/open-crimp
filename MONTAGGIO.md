# Montaggio del prototipo, pezzo per pezzo

Versione: cella della **bilancia gru 300 kg**, scatola `case/open-crimp.scad` (interruttore **KCD11**), firmware Crimpdeq **v4.x**.
**Hai la piastra marcata BX?** [Scegli fra i due progetti BX](README.md): [linguetta a slitta SS12D00G3](stl/open-crimp-wh-c06/) oppure bilanciere.

**Per il KCD11 a bilanciere:** Usa [il kit BX + KCD11](stl/open-crimp-bx-kcd11/), non gli STL standard o quelli della slitta. La base BX e la piastrina BX da **3 mm** sono comuni; **deck e coperchio** sono specifici. Servono 4 viti svasate **M2×14**. Prova a secco, senza batteria: il bilanciere deve scattare senza forzare e il piano non deve premere su resina o fili.

Quattro fasi: **A** preparazione · **B** prova al banco, solo USB · **C** batteria · **D** scatola · poi **E** calibrazione.

**Regola:** ogni passo finisce con un **controllo ✓**. Se il controllo non torna, fermati e non passare al successivo.

---

## 0 · Materiale

**Hai già:** SuperMini ×4, modulo ADS1220 viola (CJMCU) ×3, TP4056 USB-C con protezione ×6, LiPo 102530 700 mAh ×2,
KCD11 ×12, bilancia gru 300 kg. Ti avanzano pezzi: usane uno di scarto per fare pratica dove è scritto.

**Ti manca:**

| Pezzo | Serve per |
|---|---|
| Diodo Schottky **1N5819** (va bene 1N5817) | fase C: blocca i 5 V dell'USB verso la batteria |
| Resistenza SMD **3,3 kΩ** 0603 o 0805 (3 kΩ va bene uguale) | fase C: abbassa la corrente di carica |
| 4 viti **M2×12 autofilettanti a testa svasata** | fase D |
| Spugna morbida adesiva **1 mm** (poliuretano o neoprene morbido) | fase D |
| Filo in silicone **26 AWG**: rosso, nero e almeno un altro colore | tutto |
| Guaina termorestringente 1,5–2 mm, stagno con flussante | tutto |

**Attrezzi:** saldatore a punta fine, multimetro, pinzette, tronchesino, spelafili. Aiutano: flussante in pasta, treccia dissaldante.

**Modo di saldare in tutta la guida:** spella 2–3 mm, stagna il filo, infilalo nel foro, scalda insieme piazzola e filo, lascia
raffreddare fermo, taglia l'eccesso a filo. **Colla a caldo solo alla fine**, quando tutto funziona: su un prototipo che si
rifà rischi di strappare una piazzola togliendola.

---

## A · Preparazione

### A1 · Stampa
Per la BX usa gli STL linkati sopra (`case/open-crimp-bx-kcd11.scad` per il CAD). Le indicazioni da 0,5 mm sotto riguardano **solo** la piastrina della cella standard.

Per la versione standard, in `case/open-crimp.scad` cambia `part = "...";`, premi F6, esporta STL (dettagli in [case/REVISIONE.md](case/REVISIONE.md) §6).

1. `prova`: pezzetto di prova (coda con le due USB-C e finestra del KCD11). PLA va bene.
2. `deck`: il **piano**. Stampalo presto: ci appoggi le schede e tagli i fili alla lunghezza giusta.
3. `base`, `rondelle` (una piastrina con due fori), `lid` (coperchio). ABS-M30 o ASA sulla Stratasys F170 (PETG su una stampante normale). Stampa la **piastrina con strati da 0,127 o 0,254 mm**: è spessa 0,5 mm e con strati
   da 0,2 lo slicer le farebbe da 0,4 o 0,6.

✓ Sul pezzo di prova entrano USB-C delle schede vere e KCD11, senza forzare.

### A2 · Misura le schede
Con il calibro confronta SuperMini, TP4056, ADS1220, batteria e KCD11 con la tabella *Misure componenti* in
[HANDOFF.md](HANDOFF.md). ✓ Differenze sotto 0,3 mm. Se sono di più, aggiorna le misure nel file e rifai i controlli
`check`, `check_fili`, `check_montaggio`, `check_pezzi` (devono risultare vuoti) prima di stampare il resto.

### A3 · Firmware sulla SuperMini, prima di saldare
A scatola chiusa il tasto BOOT non si raggiunge: carica il firmware adesso.

1. Collega **solo la SuperMini** al PC con un cavo USB-C **dati**.
2. Apri [esp.huhn.me](https://esp.huhn.me) in Chrome o Edge → *Connect*. Se la porta non compare: tieni premuto **BOOT**, premi e
   rilascia **RESET**, rilascia BOOT, riprova.
3. *Erase*, poi `crimpdeq-merged.bin` (ultima release **v4.x** di
   [crimpdeq-firmware](https://github.com/crimpdeq/crimpdeq-firmware/releases)) all'indirizzo **0x0** → *Program*.

✓ Programmazione completata senza errori. Stacca il cavo.

---

## B · Prova al banco, solo USB

Niente batteria, TP4056, interruttore o diodo in questa fase. Schema pin per pin:

![Cablaggio pin per pin: cella, ADS1220, SuperMini](case/cablaggio-banco.svg)

Metti SuperMini e ADS1220 **sul piano stampato**, nelle loro tasche: i fili che tagli ora sono quelli definitivi.
Senza il piano lasciali lunghi 10 cm e accorciali in fase D.

### B1 · Cella
1. Togli pile, gancio e coperchio della bilancia.
2. **Fotografa** le piazzole della scheda originale con le sigle leggibili. Etichetta i quattro fili con nastro: E+, E−, S+, S−.
   Non fidarti dei colori.
3. Dissalda i fili **dal lato scheda**: non scaldare la cella e non toccare la resina sui sensori.
4. Intreccia i fili a coppie, **E+ con E−** e **S+ con S−**, circa un giro ogni centimetro. Riduce i disturbi.

✓ Con il multimetro in Ω: tra E+ ed E− e tra S+ ed S− circa **300–1500 Ω** (il ponte della cella). 0 Ω o infinito = filo
sbagliato o rotto.

### B2 · Ponticelli sull'ADS1220
Cinque collegamenti sul modulo, dal lato dei componenti (scritte leggibili):

| Ponticello | Come |
|---|---|
| AVDD – REFP0 | vicini: filo nudo corto |
| REFN0 – AIN3 | vicini: filo nudo corto |
| AVDD – DVDD | attraversano la scheda: filo **isolato** |
| AGND – DGND | attraversano la scheda: filo **isolato** |
| DGND – CLK | scavalca DVDD: filo **isolato** (CLK a massa = oscillatore interno) |

✓ Continuità sulle 5 coppie. **Nessuna** continuità tra AVDD e AGND.

### B3 · ADS1220 → SuperMini, 7 fili
| SuperMini | ADS1220 | Lunghezza da tagliare |
|---|---|---|
| 3.3 | DVDD | 70 mm |
| G | DGND | 70 mm |
| 0 | DRDY | 70 mm |
| 1 | MISO | 70 mm |
| 3 | CS | 70 mm |
| 4 | MOSI | 70 mm |
| 5 | SCLK | 75 mm (sta sull'altro lato della SuperMini e la scavalca) |

Lunghezze ricavate dai percorsi del modello più margine per spellare e fare l'ansa: confrontale sul piano.
Rosso per 3.3, nero per G.

- **ADS1220:** infila i fili **da sotto**, salda sopra, taglia a filo. Sotto il modulo passano i fili, sopra preme la spugna.
- **SuperMini:** infila i fili **da sopra**, salda sopra, taglia a filo sotto. **Sotto non deve sporgere niente**: la scheda
  appoggia piatta sul piano.

✓ Continuità filo per filo, da capo a capo. ✓ Nessun corto tra pin vicini.

### B4 · Cella → ADS1220, 4 fili
Da sotto, lasciando le coppie intrecciate fino ai pin: **E+ → REFP0**, **E− → AIN3**, **S+ → AIN0**, **S− → AIN1**.
AIN2 resta libero. **Non collegare E− a GND**: lo fa l'ADS1220 al suo interno mentre misura.

✓ Tra REFP0 e AIN3, e tra AIN0 e AIN1: di nuovo 300–1500 Ω. ✓ Tra 3.3 e G della SuperMini **non** c'è un corto
(0 Ω fisso = errore).

### B5 · Prima accensione
1. Cavo USB nella SuperMini. ✓ Si accende il LED rosso.
2. Apri [app.crimpdeq.com](https://app.crimpdeq.com) in Chrome o Edge (Android o PC: Safari su iPhone non ha Web Bluetooth),
   *Scan* → *Connect* → avvia la misura.
3. Tieni ferma la cella a vuoto, poi tira con le mani sulle due estremità.

✓ Il numero cambia quando tiri e torna indietro quando lasci. Se tirando **scende** invece di salire, inverti S+ e S−.
Se il dispositivo non si connette o non misura: fermati e mandami una foto del cablaggio. Il firmware non è mai stato
provato su queste schede.

### B6 · Rumore: serve il filtro?
1. Nella scheda *Measurements* imposta **1000** campioni/s.
2. Cella ferma a vuoto, telefono a mezzo metro, registra 10 secondi.

✓ Una banda stretta e uniforme: **niente filtro**. Picchi isolati molto più alti della banda sono il disturbo del Bluetooth
(sulla Crimpdeq V3 arrivavano a quasi 1 kg). Prima prova a intrecciare meglio e accorciare i fili della cella, lontano
dall'antenna (lato SuperMini opposto alla USB). Se i picchi restano serve il
[filtro](case/filtro-blueprint.png): la versione KCD11 della scatola non ha posto, va usata `open-crimp-slitta.scad`.

---

## C · Batteria, caricatore, interruttore, diodo

![Alimentazione: LiPo, TP4056, KCD11, diodo, SuperMini](case/cablaggio-alimentazione.png)

Due cose da sapere:
- **Il piedino 5V della SuperMini è collegato direttamente alla presa USB.** Il diodo impedisce che i 5 V del cavo USB
  arrivino al caricatore e alla batteria.
- **Il TP4056 carica a 1 A, questa LiPo accetta al massimo 0,7 A** (1C, dall'inserzione). Si cambia una resistenza.

### C1 · TP4056: corrente di carica
1. Trova **R3**: la resistenza vicino al piedino 2 del chip TP4056, di solito marcata **122** (1,2 kΩ).
2. ✓ Multimetro in Ω tra piedino 2 del chip e la piazzola **B−**: circa 1,2 kΩ. Se no, fermati e fotografa la scheda.
3. Togli R3 (flussante, scalda i due lati, sollevala con le pinzette) e salda la **3,3 kΩ** al suo posto.
   Fai prima pratica su un modulo di scarto: ne hai 6.

✓ Tra piedino 2 e B−: circa 3,3 kΩ. Corrente di carica risultante circa 0,36 A.

### C2 · Batteria → TP4056
1. ✓ Con il multimetro in V verifica quale filo della batteria è il + (i colori possono essere invertiti).
2. Taglia **un filo alla volta** a circa 30 mm, guaina, saldalo, poi l'altro. Mai i due fili a contatto, mai tagliarli insieme.
3. **+ → B+**, **− → B−**. Da sopra, taglio a filo sotto come per la SuperMini.

✓ Tra OUT+ e OUT− leggi la tensione della batteria (3,6–4,2 V). Se leggi 0 V, la protezione è scattata: collega un
caricatore USB-C alla presa del TP4056 per sbloccarla.
✓ Cavo nella presa del TP4056: LED di carica acceso. Dopo qualche minuto il chip è tiepido, non scotta.

### C3 · Interruttore e diodo
Il KCD11 va nel coperchio, infilato **da fuori**, a scatola chiusa. **Prima di saldarlo, passa i suoi due fili dall'interno
del coperchio attraverso il foro dell'interruttore**, poi saldali ai terminali fuori dalla scatola.
Senza il coperchio stampato, fai le prove di questa fase con i due fili attorcigliati a mano al posto dell'interruttore.

| Collegamento | Lunghezza |
|---|---|
| TP4056 **OUT+** → un terminale del KCD11 | 45 mm |
| altro terminale KCD11 → **diodo**, lato senza riga | il diodo saldato direttamente sul terminale |
| **riga del diodo** → **5V** della SuperMini | 60 mm, guaina su tutto il diodo |
| TP4056 **OUT−** → **G** della SuperMini | 55 mm, nello stesso foro del filo G dell'ADS1220 |

**OUT−, non B−:** collegando B− la protezione della batteria resterebbe scavalcata. Il diodo con terminale e guaina passa dal
foro del KCD11 (13,8 × 9 mm).

### C4 · Controlli dell'alimentazione
Cavo USB staccato.

1. ✓ Interruttore **spento**: tra 5V e G della SuperMini 0 V.
2. ✓ Interruttore **acceso**: tra 5V e G circa la tensione della batteria meno 0,3 V. LED rosso acceso, l'app si connette.
3. ✓ **Prova del diodo.** Interruttore acceso, cavo USB nella SuperMini: tra OUT+ e OUT− del TP4056 devi leggere **la
   batteria (al massimo 4,2 V), non 5 V**. Se leggi circa 5 V il diodo è al contrario: stacca subito il cavo.

Da qui in poi:
- si carica **solo dalla presa del TP4056** (fulmine), con l'interruttore spento;
- **spegni sempre** dopo l'uso: il LED rosso consuma anche quando il firmware dorme.

---

## D · Nella scatola

![Disposizione interna: batteria e KCD11 nella parte alta, ADS1220 sopra l'uscita dei fili, SuperMini e TP4056 in coda](case/open-crimp-dentro.png)

1. **Base** sul tavolo. **Cella** sui perni: i perni nei fori Ø6, le colonnine nelle tacche. La cella non deve toccare
   nient'altro.
2. La **piastrina a due fori** (`rondelle`) sopra la cella, attorno ai perni del solo lato fisso. ✓ A scatola chiusa non deve ticchettare né richiedere forza per chiudere. Se ha gioco o forza, misura gli spessori e correggi la piastrina; non compensare stringendo di più le viti.
3. **Piano** sulle spine. I fili della cella salgono dal foro del piano fino all'ADS1220.
4. **Componenti nelle tasche:** batteria nella tasca grande, ADS1220 sui rialzi con il foro libero per i fili, SuperMini e TP4056
   in coda con le prese sui denti del piano. Dietro le prese, i fermi laterali del piano devono prendere il bordo dei PCB senza toccare fili e saldature. Prova prima sul coupon.
5. **Fili:** ognuno con un'ansa morbida, nessuno teso. Il fascio verso la SuperMini nel corridoio centrale, il filo di GPIO5
   lungo il fianco. Niente fili sopra batteria e ADS1220, dove preme la spugna. Quando tutto funziona: una goccia di colla a
   caldo o silicone dove ogni filo esce dalla sua piazzola.
6. **Spugna morbida** da 1 mm come punto di partenza: sopra batteria, ADS1220, prese USB-C e nei due nuovi tamponi sopra la parte posteriore di SuperMini e TP4056. Sul pezzo reale verifica il punto di contatto, senza schiacciare componenti sporgenti, fili o LiPo.
7. **Coperchio** calato dall'alto: le prese entrano nelle aperture a U. Passa i fili del KCD11 prima di chiuderlo.
8. **4 viti M2** da sotto, a mano. Fermati appena la testa è a filo: nella plastica il filetto si spana subito.
9. **KCD11** dall'esterno, fino allo scatto.

✓ Prima senza batteria: chiudi, scuoti a mano e inserisci/sfila entrambi i cavi USB-C. Nessun ticchettio e nessuna scheda che scorre o ruota; il KCD11 non si sfila tirandolo leggermente.
✓ Con un piccolo carico noto, confronta lettura e ritorno a zero prima e dopo aver chiuso il coperchio, senza ritarare tra i due test. Una lieve pressione sulla scocca a riposo non deve spostare la lettura oltre il suo rumore normale. Se cambia, controlla il contatto fra plastica, fili e zona che flette. La trazione deve passare fra i due attacchi metallici, non attraverso la scatola o i perni.
✓ Interruttore acceso: si vede il LED attraverso il coperchio; l'app misura come in B5.

---

## E · Calibrazione e uso

1. Appendi il dispositivo dalle estremità forate, fermo. [app.crimpdeq.com](https://app.crimpdeq.com) → *Calibration*.
2. Punto a vuoto, poi un peso noto il più vicino possibile ai carichi che userai. Senza pesi tarati: un sacchetto d'acqua
   pesato con la bilancia da cucina, o più sacchetti insieme.
3. ✓ Verifica con un secondo peso diverso, che non hai usato per calibrare.
4. Ricalibra dopo urti, se riapri la scatola o con grandi cambi di temperatura.

**Uso:**
- dopo un po' di inattività il dispositivo dorme: per svegliarlo spegni e riaccendi;
- **non è un dispositivo di sicurezza**: non appenderci il proprio peso come ancoraggio.

## Cose non ancora verificate

- Il firmware Crimpdeq v4 non è mai stato provato su SuperMini + modulo ADS1220 (fase B5).
- Le posizioni dei pin vengono dalle foto delle inserzioni: conta la sigla stampata sulla tua scheda.
- **R3** come resistenza della corrente di carica è la disposizione comune dei moduli TP4056: si conferma con la misura in C1.
- **Autonomia:** tra batteria e chip ci sono il diodo e il regolatore della SuperMini. Il dispositivo si spegne prima che la
  batteria sia scarica, quindi una parte della carica resta inutilizzata. Quanta, si misura usando il dispositivo.
