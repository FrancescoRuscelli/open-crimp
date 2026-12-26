# Caricare la LiPo da 700 mAh sotto 0,7 A: c'è un metodo migliore?

26 dicembre 2026 · ricerca e piano. Nessuna modifica a codice, CAD o hardware.

## Domanda e vincoli

**Domanda.** Esiste un modo più facile e sicuro che sostituire a mano la minuscola R3 del TP4056?

**Vincoli.** Principiante con saldatore e multimetro; LiPo 102530 da 700 mAh, massimo 1C = 0,7 A secondo l'inserzione; tasca del BX per una scheda 28×17,3×1,2 mm con USB-C sul lato corto; 5 TP4056 di scorta; ricarica con interruttore OFF; mantenere le protezioni della batteria e il blocco dell'USB; un'unità adesso, due dopo.

**Da verificare:** R3 non è mai stata misurata. Si suppone 1,2 kΩ, cioè circa 1 A.

## In breve

1. **Per il BX adesso:** modificare **un TP4056 di scorta**, sul tavolo e senza batteria. È gratis, entra nella scocca com'è e conserva tutte le protezioni. Se non te la senti, è un lavoro di pochi minuti per chi ripara telefoni.
2. **Alternativa pronta:** [DFRobot DFR0668](https://wiki.dfrobot.com/dfr0668), 200 mA con un solo ponticello grande. Più facile da saldare, ma circa 22–24 € consegnato e **non entra così com'è**.
3. **Prossime versioni:** nessun caricatore separato. La **XIAO ESP32-C3** carica già a circa 380 mA.

## Correzione importante

Avevo scritto di collegare la nuova resistenza a **`B−`**, e lo dice anche `MONTAGGIO.md` (C1). **È sbagliato.** Nello [schema tipico del modulo](https://www.best-microcontroller-projects.com/tp4056.html) la massa del caricatore è `−` d'ingresso = `OUT−`; `B−` sta dall'altra parte dei transistor di protezione.

**La resistenza va tra PROG e il foro `−` vicino alla USB-C** (oppure la piazzola di R3 collegata a quel foro). Lo ha segnalato per primo Opus; anche Sol avverte di non usare automaticamente `B−`. Sul tuo V107 si conferma con il multimetro.

## Opzioni confrontate

| Metodo | Difficoltà | Entra nel BX? | Costo | Giudizio |
|---|---|---|---:|---|
| **TP4056 di scorta con resistenza a gambette** | una saldatura piccola, dopo aver tolto R3 | sì | ~0 € | **Scelta per il BX** |
| Stesso lavoro fatto da un riparatore | nessuna | sì | da chiedere | Ottimo se non ti fidi |
| **DFR0668 a 200 mA** | un ponticello grande | **no, va adattato** | [10,50 € + 11,99 €](https://www.amazon.it/dp/B08RB2F28J) su Amazon; [11,60 € + da 12,50 €](https://opencircu.it/product/lipo-charger-type-c) | Piano B |
| Adafruit 4410 | nessuna: 100 mA di serie | no, 24×19×7,2 mm | [15,89 €](https://www.amazon.it/dp/B08168GWVJ) | Solo fuori dalla scocca. Circa 8 ore per una carica |
| Pimoroni LiPo Amigo, 200 mA | nessuna | no, 26×21×7 mm | non verificato | Come sopra |
| Modulo 18×12 mm, 100–500 mA | da capire | sì, con adattamento | [~1 €](https://plexishop.it/bilanciatori-di-carica/10046-caricatore-usb-type-c-per-batterie-al-litio.html) + spedizione | Interessante ma **senza schema**: né chip né ponticelli documentati. Non per la prima scelta |
| Batteria che accetta 1 A | cambio batteria | no | – | Scartata. 1000 mAh è circa 37×30×10 mm e [non sempre accetta 1 A](https://www.dnkpower.com/wp-content/uploads/2023/11/DNK103035-3.7V-1000mAh-Lipo-Battery-Specification.pdf) |
| Caricatore da modellismo | serve un connettore | fuori | ~98 € (Sol) | Sproporzionato |
| XIAO ESP32-C3 | nessuna modifica alla carica | nuova scocca | [15 €](https://www.amazon.it/dp/B0B94JZ2YF) | **Prossime versioni** |

### Perché il DFR0668 non è un cambio diretto

Verificato sui [disegni](https://dfimg.dfrobot.com/wiki/17410/DFR0668_tp4056x-module_dimension_V1.0.pdf) e sullo [schema](https://dfimg.dfrobot.com/wiki/17410/DFR0668_tp4056x-module_schematics_V1.0.pdf) ufficiali:

- **Pro:** 28×16,5 mm, quasi la tasca attuale. Ponticello `200mA` = 6,8 kΩ in parallelo a 22 kΩ, circa **0,21 A**. Due resistenze CC da 5,1 kΩ: funziona anche con cavi C–C (Sol e Opus non avevano potuto confermarlo).
- **Contro:** il connettore bianco sporge dietro e verso l'alto, contro la battuta della tasca. Le piazzole per i fili sono sotto. PCB da 1,0 mm invece di 1,2. **Non ha la protezione DW01**: resterebbe solo quella dentro la LiPo, che l'inserzione dichiara e che si intravede nella foto.

## Dove i due rapporti concordano e dove no

| Punto | Sol | Opus | Decisione |
|---|---|---|---|
| Metodo per adesso | DFR0668 | modificare una scorta | **Scorta.** Sol non aveva potuto verificare l'ingombro del connettore; il disegno mostra che interferisce |
| Dove collegare la resistenza | alla massa originale di R3 | a GND, non a `B−` | **Concordano, avevo torto io** |
| Formula della corrente | 1200/R per FY4056 | 1100 o 1200 secondo il produttore | ±10%, irrilevante qui: 3,3 kΩ = 0,33–0,36 A |
| Verifica della corrente | amperometro in serie | **tensione su PROG** | **Opus:** più semplice e senza rischio di corto |
| Batteria già caricata a 1 A | prudente cambiarla | ispezionare e controllare l'autoscarica | **Ispezione e controllo.** Cambiarla se c'è un segno anomalo o se vuoi togliere il dubbio |
| Prossime versioni | BQ25185 o XIAO | LiPo Amigo Pro o PCB | **XIAO**, già scelta per l'antenna: evita un secondo caricatore |

## Quanto è grave quello che è successo

- 1 A è circa **1,4C**. Un modulo simile misurato in un test dava [0,85 A reali](https://budgetlightforum.com/t/review-measurement-charger-module-with-tp4056-controller/11902), circa 1,2C.
- Una cella paragonabile ([Jauch 102530](https://www.jauch.com/downloadfile/5bf529de79a571fded2f12d3f443eee80/680mah_-_lp102530ju_1s1p_2_wire_50mm.pdf)) ammette 1C **solo tra 15 e 45 °C**, e **0,2C (circa 140 mA) tra 0 e 15 °C**. Non è il datasheet della tua.
- La protezione interna interviene a correnti molto più alte: **non** limita la carica a 0,7 A.
- Alcune ricariche a temperatura ambiente hanno probabilmente tolto un po' di durata. È una deduzione: 4,04 V e un aspetto normale non garantiscono che sia intatta.
- **Il freddo conta più di quanto pensassimo:** mai ricaricare il sensore appena rientrato dal freddo.

## Trucchi da non fare

- **Resistenza in parallelo a R3:** la corrente **aumenta**.
- **Resistenza in serie alla batteria o ai 5 V:** non regola la carica in modo affidabile.
- **Caricatore debole, porta USB o cavo lungo** come limitatore: nessuna garanzia.
- Escludere la protezione, togliere il diodo, caricare senza controllo o sotto i 15 °C a 0,36 A.
- Caricare per prova una batteria gonfia, calda, bucata o con odore strano: va smaltita.

## Piano in ordine

### 1. Misurare R3 e guardare la batteria
- **Prerequisiti:** interruttore OFF, nessun cavo USB.
- **Consegna:** ohm ai capi di R3 sul BX e su una scorta; foto della batteria da due lati.
- **Accettazione:** se R3 è già ≥ 3 kΩ, **fermarsi: non serve altro**. Se è circa 1,2 kΩ, passo 2. Batteria non gonfia, non più spessa di circa 10,5 mm, nessun odore; altrimenti non usarla.

### 2. Preparare una scorta, sul tavolo
- **Prerequisiti:** resistenza a gambette da **3,3 kΩ** (vanno bene 3–4,7 kΩ), flussante, scheda **senza batteria e senza USB**.
- **Fare:**
  1. Trovare con la continuità quale lato di R3 suona con il foro **`−`** vicino alla USB. L'altro è **PROG**: segnarlo su una foto.
  2. Flussante, una goccia di stagno che copra **entrambi** i lati di R3, scaldare e farla scivolare via. Non fare leva.
  3. Pulire. Saldare una gamba al foro **`−`**, l'altra alla piazzola **PROG**. Guaina sulle gambe, nastro o colla per fissarla.
- **Consegna:** scorta modificata e foto prima/dopo.
- **Accettazione:** tra PROG e `−` si legge il valore della resistenza; nessun corto con i piedini vicini. Se la piazzola si stacca, buttare la scheda e passare a un'altra. Se PROG resta scollegato il chip non carica: è un guasto sicuro.
- **Se fallisce due o tre volte:** riparatore, oppure DFR0668.

### 3. Provarla prima di montarla
- **Prerequisiti:** passo 2 riuscito; batteria sana, a temperatura ambiente, non piena; polarità verificata con il multimetro.
- **Fare:** collegare la batteria a `B+`/`B−`, poi l'USB. Misurare i **volt ai capi della nuova resistenza** durante la carica.
- **Consegna:** la lettura, l'ora di inizio e la tensione finale.
- **Accettazione:** circa **1 V** a batteria non piena: con 3,3 kΩ significa 0,33–0,36 A. Scheda e batteria al massimo tiepide. Fine carica a 4,20 V ±1%, mai oltre 4,25 V. Sempre presenti, su superficie non infiammabile.

### 4. Montarla sul BX
- **Prerequisiti:** passo 3; interruttore OFF, USB scollegate.
- **Fare:** staccare per primo il + della batteria e isolarlo, poi spostare i fili uno alla volta.
- **Consegna:** foto del montaggio.
- **Accettazione:** `OUT+`/`OUT−` alla tensione della batteria; con USB nella SuperMini e interruttore ON, `OUT+`/`OUT−` **non** sale a 5 V; la presa USB-C entra bene nella scocca.

### 5. Controllare se la batteria ha sofferto
- **Prerequisiti:** ricarica completa al passo 3 o 4.
- **Fare:** interruttore OFF, misurare dopo 24 ore e dopo 7 giorni.
- **Consegna:** tre tensioni.
- **Accettazione:** nessun gonfiore o calo rapido. Un piccolo assestamento iniziale è normale. Se nel tempo continua a scendere in modo evidente, sostituire la batteria.

### 6. Aggiornare la documentazione
- **Prerequisiti:** ok a modificare i file.
- **Consegna:** `MONTAGGIO.md` C1 corretto: misura e resistenza rispetto a `−`/`OUT−`, non `B−`; resistenza a gambette; controllo della tensione su PROG; limite dei 15 °C.
- **Accettazione:** nessuna istruzione collega più PROG a `B−`.

### 7. Prossime versioni con XIAO
- **Prerequisiti:** banco prova del piano [antenna e componenti](brainstorming-antenna-picchi-componenti.md).
- **Consegna:** schema con LiPo **protetta** sui pad BAT e nessun TP4056. Con l'interruttore in serie alla batteria, si ricarica in posizione **ON**.
- **Accettazione:** corrente misurata sotto 0,45 A, fine carica regolare, nessun secondo caricatore in parallelo.

## Domande aperte

- Valore reale di R3 e datasheet esatto della LiPo.
- Hai una resistenza a gambette tra 3 e 4,7 kΩ?
- Costo di un riparatore locale: non cercato.
- Prezzi letti il 26/12, senza arrivare al pagamento. Il DFR0668 su Amazon ha solo 2 recensioni.
- Modulo da 18×12 mm: servirebbero sigla del chip e istruzioni dei ponticelli prima di fidarsi.

## Uso dei modelli

| Modello eseguito | Esito | Input | Output | Cache letta | Cache scritta | Turni | Costo riportato |
|---|---|---:|---:|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | completo | 116.869 | 10.899 | 1.490.906 | 0 | 23 | 0,49 $ |
| `anthropic/claude-opus-5-5:high` | completo | 48 | 23.198 | 1.139.930 | 93.686 | 23 | 1,16 $ |

Esecuzione `5d8ca0c4-cb38-4aeb-be45-4da5c1297168`. Il livello di ragionamento effettivo non è riportato dal sistema.
