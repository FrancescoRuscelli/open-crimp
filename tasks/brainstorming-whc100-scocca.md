# Piano · nuova scocca per la cella WHC100

**Stato: solo piano. Nessun file del progetto modificato, nessun commit.** Mockup e CAD vengono dopo le misure e l’approvazione.

## Domanda e vincoli

“Brainstorming per la nuova scocca del dinamometro nuovo che mi è arrivato, WHC100: partiamo da un design che abbiamo e rendiamolo migliore, preparami dei mockup.”

- Riusare l’elettronica comprata: SuperMini ESP32-C3 (antenna sul capo opposto alla USB-C), ADS1220 CJMCU, TP4056 USB-C protetta, LiPo 102530, KCD11 o SS12D00G3, diodo 1N5817, filtro opzionale su millefori 5×5.
- Piccola ma robusta: deve sopravvivere allo zaino. Budget basso. Stampabile su FDM e su Stratasys F170 (ABS-M30/ASA, ±0,2 mm, supporti solubili).
- **La forza passa solo nel metallo.** Non certificato per sostenere persone.
- Mockup quotati (tutte le misure sull’immagine) approvati **prima** del CAD.
- Problemi aperti del kit BX da non ripetere:
  - (a) lo zero si sposta di 0,1–0,2 kg dopo un carico e la lettura cala lentamente sotto carico;
  - (b) i picchi radio peggiorano a batteria e a scatola chiusa (fili vicino all’antenna, GPIO5 sopra l’antenna);
  - (c) la presa della TP4056 è infossata di ~0,9 mm: la sua USB-C sporge ~1,0 mm, il modello usa 1,9.
- **Misure della WHC100 sconosciute: non si inventano.**

## Fonti verificate

- **[crimpdeq-firmware README](https://github.com/crimpdeq/crimpdeq-firmware)**: la Crimpdeq usa proprio una bilancia da gru **WH-C100**, carico di progetto **1500 N (≈150 kg)**. Verificato sul clone.
- **[crimpdeq-case `dimensions.scad`](https://github.com/crimpdeq/crimpdeq-case)**, verificato sul clone. Cella:
  - piastra **80 × 40 × 4 mm**, occhielli **Ø17** a 6 mm dal bordo, anello pressato interno **Ø13,9**;
  - **4 tacche Ø6 sui bordi a x = 20 e x = 60**;
  - copertura degli estensimetri **14 × 21 × 2,5 sotto** la piastra (6,5 mm totali), fili 2 × 1,4 mm.

  La scocca **non stringe la cella**:
  - la piastra appoggia su 4 pattini a 0,3 mm dalla copertura;
  - 4 colonnine stanno nelle tacche con **0,1 mm di gioco radiale**;
  - il coperchio resta a **0,6 mm** dalla cella;
  - la batteria appoggia sulla faccia nuda della piastra, con i fermi a 0,3 mm sopra, “senza premerla sulla cella, che sposterebbe la lettura”;
  - gli occhielli escono in fessure a U.
- **[crimpdeq-pcb#38](https://github.com/crimpdeq/crimpdeq-pcb/issues/38)**, verificato via API GitHub:
  - i picchi BLE sono comparsi su **1 scheda su 3**; con gli ingressi in corto (MUX 1110) spariscono, quindi entrano da **AIN0/AIN1**, non da alimentazione o riferimento;
  - la cura che ha funzionato: **22 pF C0G + 1 nF C0G verso GND** su AIN0/AIN1 **e ferriti GHz su S+/S−** (BLM15HG102SN1D, 1 kΩ @ 100 MHz) al connettore della cella;
  - risultato a +9 dBm su USB: 1000 SPS con dev. standard 28 g, massimo 0,1 kg, 0% di picchi anomali;
  - **0 dBm è escluso**: gli iPhone perdono la connessione nelle palestre affollate.
- **[crimpdeq-pcb#36](https://github.com/crimpdeq/crimpdeq-pcb/issues/36)**: la prova **a batteria e dentro la scocca è ancora aperta** anche per Crimpdeq.
- Riportato dai ricercatori, non verificato da me:
  - [WeiHeng](https://weihengmanufacturer.com/products/wh-c100-crane-scale/): WH-C100 da **150 kg / 100 g**;
  - [EEVblog](https://www.eevblog.com/forum/repair/load-cell-strangeness/): un esemplare con **fessure da 3 mm ai due lati nel mezzo** e zero spostato per sempre dopo un sovraccarico;
  - [ICS Schneider](https://www.ics-schneider.de/waegezelle-zeigt-nach-entlastung-nicht-null-kriechen-hysterese-und-mechanische-verspannung-unterscheiden/?lang=en): come distinguere la causa di uno zero che non torna:
    - ritorno lento → **creep**, cioè la cella che cede lentamente sotto carico;
    - gradino immediato → **attrito o forza deviata nella plastica**;
    - in più cavo e temperatura;
  - [Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html): ~15 mm liberi attorno all’antenna;
  - [CNX](https://www.cnx-software.com/2025/04/09/antenna-hack-more-than-doubles-the-range-of-cheap-esp32-c3-usb-c-boards/): l’antenna della SuperMini è disegnata male e varia da scheda a scheda.
- Repo:
  - `case/open-crimp-wh-c06.scad` e `open-crimp-bx-kcd11.scad`; base comune `open-crimp.scad` con i rami BX;
  - controlli `check_vincoli.py`, `check_spessori.py`, `check_appoggi_bx.py`;
  - dimensioni calcolate del kit BX + KCD11: **69 × 57 × 25,2 → 19,7 mm**;
  - `case/fili-antenna.png`.

## Confronto tra i due ricercatori

**D’accordo su:**
- partire dal **kit BX a slitta** (`open-crimp-wh-c06.scad`). Ha piano a tasche, aperture USB a U, finestre cieche dei LED, viti M2 svasate, posto per il filtro, controlli e pezzo di prova; il KCD11 resta l’alternativa;
- **correggere la TP4056** usando `usb_out` diverso per ogni scheda (1,0 contro 1,9), oppure con un incavo;
- **antenna della SuperMini verso l’esterno**, fuori dal metallo;
- **ADS1220 sopra l’uscita dei fili della cella**, coppie intrecciate corte, GPIO5 mai sopra l’antenna;
- **niente schiuma né appoggi sulla metà libera o sugli estensimetri**;
- misurare prima, poi mockup, poi CAD.

**In disaccordo su:**
- **Fissaggio della cella.**
  - *Opus*: se la cella è la piastra 80 × 40 della Crimpdeq, scocca **intera e flottante come Crimpdeq**.
  - *Sol*: **una sola estremità fissa** (come BX), mai la metà libera, scocca di lato (“sidecar”) o a sella.
  - **Le fonti** dicono che il metodo Crimpdeq è provato proprio sulla WH-C100: pattini, tacche con gioco, niente pressione, batteria appoggiata. Su una piastra corta con le tacche è più semplice e più robusto di un fissaggio a sbalzo. Il fissaggio a un’estremità resta giusto per piastre lunghe come la BX.
  - **Decide la misura.**
- **Fonte Crimpdeq.** Sol scrive che la Crimpdeq usa una WH-C07. Il README e `dimensions.scad` del repo dicono **WH-C100**, quindi prevale Opus.
- **Portata.** L’utente aveva scritto 100 kg; WeiHeng dichiara 150 kg. **Confermato dall’utente: 150 kg.**
- Solo Opus segnala che **il filtro deve avere anche le ferriti su S+/S−**: è confermato da #38.
- Sol aggiunge: occhielli sempre esposti, bordino antipolvere solo sulla scocca, tasca della LiPo senza compressione, inserti filettati solo se si apre spesso.

## Opzioni

| | **A · Flottante tipo Crimpdeq** | **B · Una estremità fissa, sella sopra (BX evoluta)** | **C · Scocca originale WH-C100** |
|---|---|---|---|
| Quando | piastra ~80 × 40 con tacche sui bordi | piastra lunga o senza tacche, con un tratto piatto rigido | i moduli entrano nella scatola originale |
| Cella | su 4 pattini, colonnine nelle tacche con gioco 0,1 mm, coperchio a ≥0,6 mm | spine nei fori piccoli al lato fisso, ≥1 mm di aria sul lato libero | interfaccia di fabbrica |
| Rischio zero | basso (metodo provato) | medio (stretto vicino agli estensimetri = tensioni) | basso |
| Dimensioni | ~87 × 50 × 26 per la Crimpdeq; con 3 schede sfuse più grande | la più compatta in lunghezza | grande, fissa |
| Zaino | occhielli in fessure a U, bordi chiusi | estremità esposte | collaudata |
| Elettronica | 3 moduli su un piano sopra la piastra o di fianco | piano sopra la piastra, come BX | da adattare, difficile |

**Regole per tutte le opzioni:**
- capo dell’antenna in un angolo esterno, oltre il bordo del metallo, a ≥10–15 mm da metallo e fili;
- le due USB-C sulla stessa faccia;
- ADS1220 e filtro all’estremità opposta, sopra l’uscita dei fili della cella, coppie intrecciate ≤3 cm;
- fascio SPI lungo la parete; GPIO5 attraversa dal lato della USB-C;
- schermo in rame, solo come esperimento: sotto il piano, collegato soltanto al GND dell’ADS1220, a ≥10 mm dall’antenna;
- interruttore a slitta incassato, perché il bilanciere si può accendere nello zaino; il KCD11 se serve usarlo con i guanti.

## Raccomandazione

1. **Prima di disegnare:**
   - **misurare la WHC100**;
   - fare due **prove diagnostiche sul kit BX attuale**: ritorno dello zero con cella nuda, scocca aperta e scocca chiusa; picchi su USB e su batteria, a scocca aperta e chiusa. Lo zero che si sposta e i picchi potrebbero non dipendere dalla scocca, e la nuova non deve copiare l’errore.
2. **Se la piastra è 80 × 40 × 4 con tacche Ø6 a 20 e 60 mm** (molto probabile: è la cella della Crimpdeq), scegliere **l’opzione A**. Si prende l’interfaccia meccanica della Crimpdeq e il nostro piano con i 3 moduli, con antenna in un angolo esterno e ADS1220 all’uscita dei fili. Altrimenti, **B**. **C** resta il ripiego senza stampa.
3. **Filtro d’ingresso:** aggiornare il millefori con **due ferriti su S+/S−**, come #38. Va montato solo se la prova dei picchi lo richiede.

## Domande aperte

- Forma reale della WHC100: piastra Crimpdeq da 80 × 40 o elemento con fessure centrali? **Portata: 150 kg (confermato dall’utente).**
- Come era fissata la cella nella scatola originale: **non noto** (l’utente non lo sa); vale l’interfaccia Crimpdeq, provata sulla stessa cella.
- Lo zero che si sposta viene dalla scocca BX o dalla cella, dalla temperatura o dalla posizione? Lo dice la prova del sottogoal 1.
- I picchi a batteria vengono dai fili o dall’alimentazione?
- Interruttore: **per ora quello attuale (KCD11, da confermare)**; la slitta resta l’alternativa. Una o due USB-C sulla faccia?

## Sottogoal in ordine

1. **Diagnosi sul kit BX attuale.**
   - *Risultato:* 2 tabelle in questo file.
   - *Prove:*
     - zero: 20 kg per 60 s, poi 5 min scarico, da registrare con cella nuda, scocca aperta e scocca chiusa, nella stessa posizione e senza rifare la tara;
     - picchi: 30 s scarico a 1000 SPS per USB/batteria × aperta/chiusa, prima e dopo aver spostato GPIO5.
   - *Verifica:* le 2 tabelle sono complete, con la causa dello zero classificata in creep, gradino, temperatura o posizione.
2. **Scheda di misura WHC100 (M0).**
   - *Prerequisito:* cella in mano.
   - *Risultato:* `case/whc100-quote.svg/.png`.
   - *Da misurare con il calibro:*
     - piastra: L, W, T in 3 punti e la freccia, cioè quanto è incurvata (su un vetro, con spessimetro);
     - fori: Ø, anello interno, centri e interassi;
     - tacche e fessure: posizione, larghezza, profondità, raggi;
     - resina e copertura: impronta e altezza massima su entrambe le facce;
     - fili: punto e direzione di uscita, numero, colori, Ø, lunghezza;
     - elettrico: resistenze E+/E−, S+/S− e le 4 coppie incrociate; materiale (calamita); massa; etichetta;
     - come era fissata nella scatola originale.
   - *Foto:* a piombo, con un righello sullo stesso piano, entrambe le facce e i bordi, macro di resina e uscita dei fili, etichetta.
   - *Verifica:* ogni quota è disegnata sulla foto; l’utente conferma.
3. **Mockup quotati delle opzioni A e B** (immagini, non CAD).
   - *Prerequisito:* 2.
   - *Risultato:*
     - M1, pianta: L × W esterni, parete, ingombri delle schede, zona antenna, distanze antenna→ADS e antenna→metallo, giochi sul lato libero;
     - M2, sezione lungo la cella attraverso gli estensimetri: altezze, aria sopra e sotto, piano, giunzione, viti;
     - M3, sezioni trasversali al lato fisso e alla metà libera;
     - M4, faccia USB: centri delle aperture, tasca per il connettore del cavo, TP4056 a filo;
     - M5, fianco: interruttore e LED;
     - M6, fili: lunghezze, intrecci, filtro con ferriti, percorso di GPIO5;
     - M7, esploso numerato;
     - M8, pezzo di prova.
   - *Verifica:* tutte le misure sono sulle immagini; l’utente sceglie un’opzione e approva.
4. **Aggiornare il disegno del filtro con le ferriti su S+/S−.**
   - *Risultato:* `case/filtro-blueprint.png` e `case/filtro/layout.py` aggiornati, o una variante.
   - *Verifica:* `python3 case/filtro/layout.py` stampa “layout OK”; il filtro sta ancora sotto l’ADS1220 (altezza ≤ spazio libero).
5. **CAD dell’opzione approvata.**
   - *Prerequisito:* 3.
   - *Risultato:* `case/open-crimp-whc100.scad`, derivato dal ramo BX a slitta; `usb_out` diverso per ogni scheda (TP4056 = 1,0 mm).
   - *Verifica:*
     - `part=check`, `check_montaggio`, `check_pezzi` e `check_fili` danno volume **vuoto**;
     - `check_vincoli.py` e `check_spessori.py` sono puliti; i punti dove la cella flotta apposta sono giustificati;
     - gioco sul lato libero ≥1,0 mm, oppure gioco Crimpdeq (0,1 mm radiale, coperchio ≥0,6 mm);
     - distanza antenna→fili della cella ≥15 mm.
6. **Pezzo di prova su FDM e F170.**
   - *Risultato:* STL della prova, foto.
   - *Verifica:*
     - facce delle USB-C a filo ±0,3 mm, con lo scatto del cavo su entrambe;
     - uno spessimetro da 1,0 mm passa sul lato libero (oppure le colonnine entrano nelle tacche senza forzare);
     - l’interruttore scorre.
7. **Montaggio completo e prove.**
   - *Prerequisito:* 6.
   - *Verifica:*
     - ritorno dello zero a scocca chiusa uguale a quello a scocca aperta, entro il rumore;
     - picchi a batteria e a scocca chiusa ≤ quelli su USB a scocca aperta: massimo ~0,1 kg, ≤0,3% di picchi anomali a 1000 SPS, ≥970 campioni/s, nessun nuovo buco;
     - peso noto (acqua) entro ±1% a scocca chiusa;
     - prova dello zaino e caduta da 1 m su legno: niente crepe, niente parti che sbattono dentro.
8. **Documentazione.**
   - *Risultato:* `stl/open-crimp-whc100/` con README e anteprima; voci in `stl/LEGGIMI.md`, `MONTAGGIO.md` e `HANDOFF.md`.
   - *Verifica:* i link funzionano; l’anteprima corrisponde agli STL.
