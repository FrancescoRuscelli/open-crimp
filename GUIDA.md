# Open-crimp · prima costruzione

**Obiettivo della prima prova:** vedere sul telefono una misura che cambia quando applichi un piccolo peso noto. Per ora bastano la cella della bilancia Amazon, le due schedine e un cavo USB dati. Lascia intatta la WH-C06 che usi con Frez.

**Foglio unico:** [scarica il PDF per la stampa A4 orizzontale](case/foglio-cablaggio.pdf). Le linee collegano le sigle, non le posizioni fisiche dei fori. Le fonti delle fotografie sono nella tabella sotto.

![Sei componenti e collegamenti della prova USB](case/foglio-cablaggio.jpg)

### Riconosci i pezzi prima di saldare

Foto dalle inserzioni e dalla guida Crimpdeq. **Servono a riconoscere i pezzi, non a identificare i pin dalla loro posizione.** Le foto dei venditori possono mostrare più varianti: leggi sempre le sigle sulla tua scheda.

| Cella di carico | Modulo ADS1220 | ESP32-C3 SuperMini |
|---|---|---|
| ![Bilancia aperta, esempio Crimpdeq](https://raw.githubusercontent.com/crimpdeq/crimpdeq-book/main/src/assets/crane_disassembly.png) | ![Modulo ADC dell’inserzione AliExpress](https://ae-pic-a1.aliexpress-media.com/kf/Sd1fd59661605496e91f5a0b91ea78af3N.jpg) | ![SuperMini dell’inserzione Amazon](https://m.media-amazon.com/images/I/71YwmPhyJtL._AC_SX300_SY300_QL70_ML2_.jpg) |
| **Sente la trazione.** È il pezzo di metallo da cui escono i quattro fili. [Esempio smontato](https://github.com/crimpdeq/crimpdeq-book/blob/main/src/assembly/prototype.md), non una foto della tua cella. | **Legge la cella.** Qui arrivano i quattro fili; cerca `AIN0`, `AIN1`, `AIN3`, `REFP0`, `REFN0`. [Foto del venditore](https://it.aliexpress.com/item/1005013069925333.html): variante ADS1220, non ADS1120. | **Manda i dati al telefono.** Questa è la scheda con la USB-C da collegare al PC nella prima prova. [Foto del venditore](https://www.amazon.it/dp/B0DGX59RJL). |

**Per dopo: questi tre pezzi non si collegano nella prova USB.**

| TP4056: caricatore, non SuperMini | LiPo: batteria | KCD11: interruttore |
|---|---|---|
| [![Caricatore TP4056](https://m.media-amazon.com/images/I/71dwq0k3boL._AC_SY300_SX300_QL70_ML2_.jpg)](https://www.amazon.it/dp/B0FQBRN394) | [![Batteria LiPo](https://m.media-amazon.com/images/I/517EtTv6SyL._AC_SY300_SX300_QL70_ML2_.jpg)](https://www.amazon.it/dp/B0DPRWP48D) | [![Interruttore KCD11](https://m.media-amazon.com/images/I/51IO95nXiHL._SX342_SY445_QL70_ML2_.jpg)](https://www.amazon.it/dp/B0GT1DY4MY) |

### 1 · Apri e misura, senza dissaldare

![Foto ingrandita: piastra metallica, zona dei sensori e scheda originale](case/cella-spiegata.jpg)

[Foto originale: Crimpdeq Book](https://github.com/crimpdeq/crimpdeq-book/blob/main/src/assets/crane_disassembly.png). È un esempio: sulla tua bilancia la disposizione può cambiare.

Togli pile, gancio e carico dalla bilancia. Fotografa dove arrivano i fili sulla scheda originale: devono vedersi le sigle delle piazzole. Misura la piastra (lunghezza, larghezza, spessore), diametro e distanza fra i centri dei fori. Annota anche quanto sporge la copertura del sensore e da dove escono i fili. **Non forare, limare o piegare la cella.**

### 2 · Prima accensione sul tavolo, solo via USB

![Schema della prova: la cella va all’ADS1220, poi alla SuperMini; USB dal PC e Bluetooth al telefono](case/prova-usb.svg)

#### Cosa saldare, filo per filo

![A sinistra i sette fili fra schede; a destra i quattro della cella e i due collegamenti di riferimento](case/saldature.svg)

**Prima:** niente USB né batteria. Etichetta i quattro fili in base alle sigle sulla vecchia scheda, poi dissaldali **dal lato scheda**, senza scaldare la cella. Se non riconosci E+, E−, S+ e S−, fermati e fotografa le piazzole. Non indovinarli dai colori.

1. **SuperMini → ADS1220.** Salda un filo per ciascuna coppia: `3V3 → VCC`, `GND → GND`, `GPIO5 → SCLK`, `GPIO4 → DIN`, `GPIO3 → CS`, `GPIO1 → DOUT`, `GPIO0 → DRDY`. Usa VCC solo se il tuo modulo accetta 3,3 V su quel pin. Se ha alimentazioni separate o ponticelli di fabbrica, verifica prima lo schema specifico.
2. **Cella → ADS1220.** Per replicare il circuito V4: `S+ → AIN0`, `S− → AIN1`, `E+ → 3V3`, `E− → AIN3`. Per i riferimenti, `REFP0` deve essere collegato allo stesso punto di `E+`, e `REFN0` allo stesso punto di `E−`. Nel disegno i quattro fili della cella sono separati dai due ponti corti sulla schedina ADS1220. Verifica a circuito spento che il modulo consenta questi collegamenti; aggiungi i due ponticelli solo se mancano. Non collegare E− anche a GND in questo schema.
3. **Come fare un giunto:** spella pochi millimetri, prestagna il filo, appoggialo alla piazzola e scalda insieme filo e piazzola finché lo stagno li unisce. Lascia raffreddare senza muoverlo. Nessun filo di rame libero deve toccare la piazzola vicina.
4. **Prima dell’USB:** con il multimetro in continuità controlla ogni filo da capo a capo e verifica che non ci sia un corto stabile fra 3V3 e GND. Se trovi un corto, non alimentare. Per questa prova non saldare LiPo, interruttore, TP4056 o LED.
- Sulla scheda nuova prova il [firmware Crimpdeq v4.x](https://github.com/crimpdeq/crimpdeq-firmware/releases): `crimpdeq-merged.bin` a `0x0` con [ESP Web Flasher](https://esp.huhn.me). È una prova: questo montaggio non è una V4 ufficiale e la compatibilità non è ancora verificata.

### 3 · Verifica una misura prima di progettare gli incastri

Apri [app.crimpdeq.com](https://app.crimpdeq.com) in Chrome, connettiti e avvia la misura. Prova a vuoto, poi applica un piccolo carico noto **agli attacchi metallici**. Se il valore segue il carico, calibra con zero e un peso noto e controlla con un secondo peso diverso. Se non cambia, verifica i collegamenti prima di calibrare. Non appenderti al prototipo e non usarlo come dispositivo di sicurezza.

### 4 · Prova la scatola, poi decidi la finitura

![Sezione: cella passante, ripiano su gradini, schede in tasche, nervature dal coperchio](case/montaggio-interno.jpg)

![Tre proposte di forma: A arrotondata, B sfaccettata, C a capsula](case/mockups.png)

Misura anche le schede ricevute, il corpo del KCD11 con i terminali e la batteria. Riporta le quote in `case/open-crimp.scad`. Stampa **solo una prova d’ingombro**: inserisci i componenti senza alimentarli e prova entrambi i cavi USB e l’interruttore. Niente pressione su sensore o LiPo; cella e attacchi metallici devono portare tutto il carico, non la plastica.

#### Fissaggio per un oggetto da portare in giro

Tasche e nervature da sole non bastano: ogni pezzo va bloccato in tutte e tre le direzioni, e le saldature non devono lavorare.

**Regola: niente deve premere sulla cella.** Una spinta costante sulla piastra sposta lo zero e, se la spugna si assesta, lo fa derivare. Per questo nella scatola attuale (`case/open-crimp.scad`) tutto è **appeso al coperchio** e resta ad almeno 0,5 mm dalla piastra:

- **Batteria:** VHB tra il lato superiore e il soffitto, nervature sui lati. I fili escono dall'angolo -Y verso il TP4056.
- **SuperMini e TP4056:** la USB-C entra nella sua apertura, un quadratino di VHB va tra la presa e il soffitto, una nervatura dietro il PCB regge la spinta del cavo.
- **ADS1220:** capovolto, VHB tra il lato liscio e il tassello del soffitto; i fili della cella salgono da sotto.
- **KCD11:** si incastra nel suo foro.

Montaggio: coperchio capovolto sul tavolo, si attaccano i pezzi, si salda, poi si chiude con la base (che porta la cella sui perni). I punti sotto restano validi, tranne la spugna che preme: qui **non** si usa.

1. **Tasca a misura + spugna compressa.** La tasca blocca i lati; chiudendo il coperchio la spugna si schiaccia di circa 0,5–1 mm. Deve premere, non solo toccare.
2. **Ponticello avvitato sulla SuperMini.** Barretta stampata avvitata alla scatola, che preme sulla scheda (la vite va nella plastica, non nella scheda). Regge le spinte del cavo USB.
3. **Biadesivo in schiuma (tipo VHB) sotto ADS1220 e TP4056.**
4. **Batteria in tasca chiusa con spugna su tutti i lati**, o tenuta da una fascetta. Mai premuta su spigoli o viti.
5. **Saldature rinforzate.** Goccia di colla a caldo o silicone dove il filo esce dalla piazzola, e ansa morbida. Con le vibrazioni si rompono le saldature prima delle schede.
6. **Niente spugnetta antistatica nera/rosa** dentro la scatola: è conduttiva.

**Prova finale:** scatola chiusa, scuotila forte vicino all’orecchio. Se qualcosa si muove, va sistemato.

![Idea opzionale: finestra fumé con LED spento e acceso](case/capsula-fume.png)

**Batteria per ultima.** Non seguire ancora il cablaggio LiPo dell’handoff: il TP4056 è un caricatore, non un regolatore a 5 V. Prima verifica la corrente di carica ammessa dalla tua cella (non presumere che accetti 1 A), la regolazione della SuperMini sull’intero intervallo della LiPo e l’isolamento fra USB e batteria. Fino a quella verifica continua via USB soltanto. Finestra, LED e schermo possono aspettare.
