# Antenna, picchi e componenti: cosa fare sul BX e cosa comprare per le prossime versioni

26 dicembre 2026 · ricerca e piano. Nessuna modifica a codice, CAD o hardware.

## Domanda e vincoli

**Domanda.** Cercare in rete gli stessi guasti (buchi/disconnessioni BLE e picchi nella forza), dire se le correzioni proposte bastano, e rivedere **tutti** i componenti per le prossime versioni: tenere, cambiare, aggiungere.

**Vincoli.** Saldatura hobbistica; un'unità adesso, due dopo (BX 133×45×4 e WH-C100, presunta 80×40×4); compatto, chiuso alla magnesite, robusto nello zaino; 1000 SPS; nessun cavo penzolante nel prodotto finito; mai togliere il blocco che protegge la batteria dall'USB; solo il metallo porta carico; riusare i pezzi già comprati (SuperMini ×4, ADS1220 ×3, TP4056 ×6, LiPo ×2, 1N5817/18/19).

**Ricerca.** Due ricercatori indipendenti con lo stesso testo (`gpt-6.2-sol:high`, `claude-opus-5-5:high`), più una verifica mia su fonti primarie, tracce e foto del BX.

> **Aggiornamento 26/12, dopo le prove:** la saldatura `G` è buona. I picchi spariscono scavalcando il 1N5817: la causa è la tensione persa nel diodo. I passi 1, 2 (solo `G`) e 4 sono superati; non fare la prova power bank + interruttore ON se il diodo è scavalcato.

## In breve

1. **Buchi:** diagnosi confermata, segnale debole. L'antenna della SuperMini è un difetto noto. Il filo da 31 mm su `G` resta sensato, ma prima vanno sistemate due cose gratis: **la saldatura di `G`** e **i fili vicino all'antenna**.
2. **Picchi:** avevo dichiarato troppo presto che il regolatore non ce la fa. **La stessa misura si spiega anche con una cattiva saldatura di massa.** Prima si distingue, poi si compra.
3. **Prossime versioni:** passare a **XIAO ESP32-C3**. Tenere l'ADS1220. Aggiungere il filtro d'ingresso.
4. **Da comprare ora:** al massimo **una** XIAO per la prova. Il resto dopo le misure.

## Cosa è emerso di nuovo

### La saldatura di `G` (dalle tue foto, da verificare)

Nella foto `PXL_20261222_162410185.jpg` la saldatura su `G` della SuperMini è opaca, granulosa e con residui bruciati, a differenza di `5V` e `3V3`. La foto è precedente al 1N5817: potrebbe essere già stata rifatta.

Perché conta: da `G` passa **tutta la corrente di ritorno quando vai a batteria**. Con PC, caricatore o power bank il ritorno passa invece dalla presa USB.

- Avevo suggerito di misurare con il nero su `OUT−`. Se è andata così, 3,27 V contro 3,31 V può essere **caduta sulla massa** e non sul regolatore: con circa 80–100 mA medi bastano 0,4–0,5 Ω.
- A ogni trasmissione (fino a ~190 mA) la massa dell'ADC si sposterebbe rispetto alla SuperMini: picchi a batteria, quasi niente via USB. È proprio quello che vediamo.
- Il ME6211, se è quello montato, dichiara cadute inferiori ai 0,46 V che ha a disposizione ([Opus cita LCSC](https://item.szlcsc.com/424054.html), foglio dati non riaperto da me). Quindi il regolatore al limite è **possibile, non dimostrato**.

### I fili accanto all'antenna (dalle tue foto)

In `PXL_20261223_020019637.jpg` il filo bianco del pin `0` fa un anello a pochi millimetri dall'antenna ceramica (il pezzetto rosso «C3»). L'antenna è inoltre rivolta verso l'ADS1220, con LiPo e piastra d'acciaio vicine. [done.land](https://done.land/components/microcontroller/families/esp/esp32/developmentboards/esp32-c3/c3supermini/) sconsiglia fili in quella zona e segnala lotti col quarzo a 0,3 mm dall'antenna invece di almeno 1 mm. Nella foto la distanza sembra intermedia: non basta per giudicare il lotto.

### Un «oscilloscopio» gratis nell'ADS1220

L'ADS1220 può misurare **la propria alimentazione** (`MUX = 1101`, AVDD/4 con riferimento interno) e **gli ingressi in corto** (`MUX = 1110`): [datasheet TI](https://www.ti.com/lit/ds/symlink/ads1220.pdf), §8.3.11–8.3.12. Con un firmware di prova vediamo a 1000 SPS se i 3,3 V calano a ogni trasmissione e da dove entrano i picchi, senza strumenti. TI la definisce una misura grossolana: basta per vedere un calo, non per quantificarlo bene.

## Dove i due rapporti concordano e dove no

| Punto | Sol | Opus | Verifica e decisione |
|---|---|---|---|
| Causa dei buchi | geometria radio, non per forza la massa | antenna debole + massa corta | **Segnale debole: certo.** Che il cavo agisca come massa è l'ipotesi più probabile, non l'unica |
| Filo 31 mm su `G` | sì, provando 25/31/35 mm e angoli | sì, a ≥10 mm da acciaio e fili della cella | **Sì, da misurare.** Nessuno ha trovato misure pubblicate su SuperMini |
| Filo sull'antenna | solo su una scheda di scorta | da provare | **Scorta.** +6…10 dB in Wi-Fi ([Neufeld](https://peterneufeld.wordpress.com/2025/03/04/esp32-c3-supermini-antenna-modification/)), ma in [un'altra prova](https://github.com/atechofficials/espnow-mesh-system/blob/main/docs/esp32_c3_supermini_wifi_tests/README.md) migliorava la ricezione e falliva la trasmissione |
| Picchi: primo rimedio | filtro d'ingresso | filtro d'ingresso | **Prima la diagnosi.** Su Crimpdeq i picchi c'erano **anche via USB** (16%) e sparivano con gli ingressi in corto ([#86](https://github.com/crimpdeq/crimpdeq-firmware/issues/86)); da noi via USB quasi non ci sono. Può essere un percorso diverso |
| 10 Ω + 220–470 µF | troppo grande, meglio 22–47 µF | da scartare | **Correggo la mia proposta:** eventualmente 10 Ω + 47 µF ceramico, solo se la causa è l'alimentazione. (Opus scrive 4,7 s: sono 4,7 **ms**) |
| Disconnessioni per timeout Linux di 420 ms | – | sì, in parte | **Falso nel nostro caso:** nelle tracce il timeout negoziato è 4.000 ms |
| Diodo USB già presente nella SuperMini | – | fonti in conflitto | [sigmdel](https://sigmdel.ca/michel/ha/esp8266/super_mini_esp32c3_en.html) dice VBUS diretto su `5V`. **Trattarlo come assente:** il 1N5817 resta |
| Misure PCB Crimpdeq V4 | 17×31,5 mm | 17×25,75 mm | **31,5 mm** la V4 pubblicata; 25,75 è la versione successiva, non ancora rilasciata |
| Prossima scheda | XIAO | XIAO | **XIAO**, verificata sullo schema |

**Un'antenna migliore può peggiorare i picchi?** In teoria sì, più energia vicino all'ADC. Nei nostri dati è successo il contrario: col cavo 7,4% → 4,1%, probabilmente per le minori ritrasmissioni. Si controlla a ogni passo.

**Firmware.** Una memoria più lunga trasforma crisi brevi in ritardi, non recupera margine radio. Sincronizzare misura e trasmissione è poco pratico: i tempi li decide il PC. La modalità Coded a 125 kbit/s non regge comodamente 1000 SPS. Nessuna sostituisce l'antenna.

## Componenti: tenere, cambiare, aggiungere

| Componente | BX di adesso | Prossime versioni | Perché |
|---|---|---|---|
| **ESP32-C3 SuperMini** | tenere e correggere | **cambiare: XIAO ESP32-C3** | Antenna esterna inclusa, 21×17,8 mm. Confronto BLE diretto a sfavore della SuperMini: [sigmdel](https://sigmdel.ca/michel/ha/esp8266/super_mini_esp32c3_org_en.html) |
| **ADS1220 CJMCU** | tenere | **tenere** | Il rumore di fondo è quello del chip. Riserva documentata: [Olimex BB-ADS1220](https://www.olimex.com/Products/Breadboarding/BB-ADS1220/open-source-hardware). Altri ADC richiederebbero un driver nuovo; non confrontati a fondo |
| **TP4056** | tenere, con R3 da 3,3 kΩ | **togliere** | La XIAO carica già, a ~380 mA: adatto a 700 mAh |
| **LiPo 102530** | tenere | **tenere** | Nella foto si vede il circuitino di protezione: serve, la XIAO non lo ha. Più piatta solo per ragioni di spazio |
| **1N5817** | tenere | **non serve** | La XIAO ha già MOSFET per la batteria e diodo per l'USB ([schema v1.3](https://files.seeedstudio.com/wiki/XIAO_WiFi/Resources/XIAO_ESP32C3_v1.3_SCH_260116.pdf), p. 3) |
| **KCD11** | tenere | tenere | Va in serie al + della batteria. Con la XIAO si ricarica con interruttore **ON** |
| **Regolatore 3,3 V** | verificare | incluso (TLV75733) | Riceve la batteria quasi senza perdite |
| **Cablaggio** | rifare `G`, accorciare, intrecciare | **basetta millefori** | Meno fili, ADC vicino all'uscita della cella, antenna sul bordo opposto |
| **Filtro ingresso ADC** | solo se la diagnosi lo indica | **aggiungere** | Collaudato da Crimpdeq: 1 kΩ, 10 nF, 1 nF e 22 pF C0G, ferriti BLM15/18HG102 ([PCB](https://github.com/crimpdeq/crimpdeq-pcb)). La prova loro a batteria e in scatola è [ancora aperta](https://github.com/crimpdeq/crimpdeq-pcb/issues/36) |
| **Misura batteria MAX17048** | no | **facoltativo, utile** | La XIAO non legge la batteria. Firmware già pronto; ~6 €, ma 25,7×20,3×7,2 mm |
| **LED WS2812** | no | facoltativo | Comodo, ma consuma e può disturbare |
| **Antenna** | filo su `G` | inclusa, fissata al coperchio | Lontana da piastra e LiPo |

**Alternativa per il BX: SuperMini Plus.** Stessa sagoma (22,52×18 mm), stessi pin compresi `0` e `1`, connettore per antenna esterna ([scheda](https://mischianti.org/esp32-c3-supermini-plus-v2-high-resolution-pinout-datasheet-and-specs/)). Entrerebbe nella scocca attuale senza cambiare i pin nel firmware. Contro: un ponticello minuscolo da saldare, LED sempre alimentato, varianti diverse, nessun negozio italiano verificato. È il **piano B del BX**, non la prima scelta.

## Tre strade per le prossime versioni

Solo elettronica, senza cella, scocca e spedizione. Cifre indicative.

| Strada | Costo per unità | Pro | Contro |
|---|---:|---|---|
| **A. Moduli attuali corretti** | 2–6 € in più | pezzi già in casa | antenna sempre al limite, molte saldature |
| **B. XIAO + ADS1220 + filtro** | **~20–30 €**, meno riusando ADS1220 e LiPo | antenna, carica e protezione USB risolte insieme; niente TP4056 e diodo | due pin da spostare nel firmware, scocca da adattare |
| **C. PCB Crimpdeq V4 montata** | ~90–160 € a **lotto**, stima non preventivo | la più compatta e collaudata | minimo 5 PCB, uso solo personale ([licenza](https://github.com/crimpdeq/crimpdeq-pcb/blob/main/LICENSE)), adattamento alle nostre celle non verificato |

**Raccomandazione: B.** La C ha senso solo con un preventivo reale e se vuoi tutte e due le unità uguali. Passare a nRF52 non è giustificato: andrebbe riscritto il firmware.

## Lista acquisti

| Quando | Cosa |
|---|---|
| **Ora, facoltativo** | **1× XIAO ESP32-C3** (Seeed 113991054, con antenna). Prezzi visti nei risultati di ricerca del 26/12: [DigiKey](https://www.digikey.it/it/products/detail/seeed-technology-co-ltd/113991054/16652880) 5,21 € IVA incl., [Reichelt](https://www.reichelt.com/it/it/shop/prodotto/xiao_esp32c3_wifi_bt_senza_intestazione-358356) 5,54 € e «pronta consegna», [TME](https://www.tme.eu/it/details/seeed-113991054/kit-per-trasmissione-dati/seeed-studio/xiao-esp32c3/) 6,65 € da 3 pezzi, [Farnell](https://it.farnell.com/seeed-studio/113991054/scheda-sviluppo-risc-arduino-board/dp/4060379) 4,71 € + IVA. Spedizione da controllare |
| **Se mancano** | flussante, treccia dissaldante, filo isolato rigido, guaina |
| **Dopo la diagnosi** | kit filtro C0G + 1 kΩ + ferriti; oppure 10 Ω e 47 µF ceramico; seconda XIAO; MAX17048 |
| **Solo se il diodo è davvero il problema** | diodo ideale già montato, per esempio [Adafruit LM73100](https://learn.adafruit.com/adafruit-lm73100-ideal-diode-breakout/overview), 2,7–23 V. Ingombrante; disponibilità UE non verificata |
| **Non comprare** | altre SuperMini normali, 470 µF, HX711, scheda dimostrativa LM66100, moduli «diodo ideale 3–30 V» senza dati a 3,7 V |

## Piano in ordine

Una modifica alla volta. Per ogni confronto: stesso punto, batteria, +9 dBm, stesso PHY, monitor acceso, **3 registrazioni da 60 s**, perché l'RSSI da solo si è spostato di circa 10 dB nella stessa sera.

**Prima di qualsiasi ricarica dal TP4056:** misurare R3 (interruttore OFF, nessun cavo). ~3,3 kΩ = ~0,36 A, bene. ~1,2 kΩ = ~1 A, oltre i 0,7 A della LiPo: non ricaricare finché non è sostituita ([MONTAGGIO.md, C1](../MONTAGGIO.md)). Vale anche per la prova «batteria carica».

### 1. Controllare la massa `G` — 5 minuti, senza saldare
- **Prerequisiti:** multimetro.
- **Fare:** (a) spento, cavi USB scollegati e interruttore OFF: resistenza tra `OUT−` e il guscio metallico della USB-C della SuperMini, meno quella dei puntali uniti; (b) a batteria con Record: **millivolt** tra gli stessi due punti; (c) 3V3 misurato rispetto al guscio, non a `OUT−`. Se il guscio non risulta collegato a `G`, usare la piazzola `G` stessa.
- **Consegna:** tre numeri e una foto nitida di `G`.
- **Accettazione:** sotto 0,2 Ω e sotto 10 mV la massa è buona. Oltre 20 mV va rifatta. In mezzo, ripetere.

### 2. Rifare `G` e allontanare i fili dall'antenna
- **Prerequisiti:** passo 1 e foto; tutto spento, USB scollegate.
- **Fare:** pulire e risaldare `G` con flussante se dubbia; poi spostare l'anello bianco e gli altri fili lontano dal pezzetto rosso «C3».
- **Consegna:** registrazioni prima, dopo `G`, dopo i fili.
- **Accettazione:** nessun corto `G`–`5V` o `G`–`3V3`; RSSI e picchi confrontati separatamente per le due modifiche.

### 3. Filo da 31 mm su `G`
- **Prerequisiti:** passo 2; ancora sotto −76 dBm.
- **Fare:** filo isolato, dritto dal lato USB-C, a ≥10 mm da piastra e fili della cella. Se aiuta poco, provare 25 e 35 mm.
- **Consegna:** confronto con e senza filo.
- **Accettazione:** RSSI mediano ≥ −76 dBm, nessuna crisi in 3×60 s, picchi non peggiorati. Se fallisce: SuperMini Plus, o modifica dell'antenna su una scheda di scorta.

### 4. Capire da dove entrano i picchi
- **Prerequisiti:** passo 2 (può bastare già quello). Per (b) serve il tuo ok a un nuovo firmware di prova.
- **Fare:** (a) power bank nella SuperMini **con interruttore ON**, dopo aver riverificato che tra `OUT+` e `OUT−` ci sia la tensione della batteria e non 5 V; (b) firmware con tre modalità: normale, ingressi in corto, misura di AVDD.
- **Consegna:** percentuale di picchi per caso e grafico dei 3,3 V a 1000 SPS.
- **Accettazione:** una causa scelta con questa regola:

| Risultato | Causa probabile | Correzione |
|---|---|---|
| Spariscono dopo aver rifatto `G` | massa | fatto |
| Restano con ingressi in corto, AVDD cala | alimentazione | batteria carica come verifica, poi 10 Ω + 47 µF, poi diodo ideale |
| Spariscono con ingressi in corto | radio nei fili della cella | intrecciare e filtro Crimpdeq |
| (a) dà di nuovo molti picchi | cablaggio della batteria come antenna | accorciare e intrecciare + e − |

### 5. Applicare una sola correzione ai picchi
- **Prerequisiti:** causa del passo 4.
- **Consegna:** registrazioni prima/dopo e controllo con un peso noto.
- **Accettazione:** picchi sotto **0,5%** a batteria carica e a circa 3,75 V; calibrazione entro l'errore del peso di riferimento.

### 6. Provare in scatola chiusa
- **Prerequisiti:** passi 3 e 5.
- **Consegna:** 5 minuti a 1000 SPS col PC e col Pixel, corpo in mezzo e tirate vere.
- **Accettazione:** zero buchi e disconnessioni, RSSI mai stabilmente sotto −80 dBm.

### 7. Banco prova XIAO per le prossime versioni
- **Prerequisiti:** una XIAO; ok a modificare il firmware.
- **Fare:** spostare MISO da GPIO1 a GPIO10 e DRDY da GPIO0 a GPIO20, che sulla XIAO sono esposti; togliere l'allarme del MAX17048 da GPIO10. Montare l'antenna **prima** di accendere.
- **Consegna:** firmware compilato e confronto con la SuperMini corretta, stesso punto.
- **Accettazione:** 980 campioni/s senza buchi per 10 minuti, RSSI migliore di almeno 6 dB, picchi sotto 0,5% a batteria. Se fallisce, chiedere il preventivo della strada C.

### 8. Riportare le scelte in scocca e documenti
- **Prerequisiti:** passi 6 e 7, WH-C100 misurata.
- **Consegna:** concetto aggiornato con antenna sul bordo, basetta e filtro; correzione di `HANDOFF.md` e di `firmware/radio-test/report-2026-12-26.html`, che oggi presentano il regolatore in dropout come causa e i 220–470 µF come proposta.
- **Accettazione:** nessun conflitto tra documenti e risultati; mockup approvato prima del CAD.

## Domande aperte

- La saldatura `G` della foto è ancora quella, o l'hai rifatta mettendo il 1N5817?
- Con il nero dove hai misurato 3,27 V e 3,31 V: su `G` o su `OUT−`?
- Che sigla c'è sul regolatore della SuperMini, il componente a 5 piedini?
- Quanto cambia tutto con coperchio chiuso e piastra al suo posto? Le prove di questa notte sono a scocca aperta.
- Prezzo reale della Crimpdeq V4 montata, lotto della SuperMini, disponibilità UE della SuperMini Plus: non verificati.
- Nessuna misura con oscilloscopio o strumenti RF. Le percentuali del BX vengono da **un solo esemplare**.

## Uso dei modelli

| Modello eseguito | Esito | Input | Output | Cache letta | Cache scritta | Turni | Costo riportato |
|---|---|---:|---:|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | completo | 155.470 | 14.193 | 1.675.480 | 0 | 22 | 0,62 $ |
| `anthropic/claude-opus-5-5:high` | completo | 54 | 28.835 | 1.701.786 | 136.145 | 25 | 1,60 $ |

Esecuzione `e93fc9f6-817f-4c8e-8b86-82d1da73a65a`. L'ampliamento sui componenti è stato inviato con lo stesso testo a entrambi, e compare in entrambi i rapporti. Il livello di ragionamento effettivo non è riportato dal sistema.
