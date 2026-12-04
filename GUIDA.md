# Open-crimp · prima costruzione

**Obiettivo della prima prova:** vedere sul telefono una misura che cambia quando applichi un piccolo peso noto. Per ora bastano la cella della bilancia Amazon, le due schedine e un cavo USB dati. Lascia intatta la WH-C06 che usi con Frez.

### 1 · Apri e misura, senza dissaldare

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

![Tre proposte di forma: A arrotondata, B sfaccettata, C a capsula](case/mockups.png)

Misura anche le schede ricevute, il corpo del KCD11 con i terminali e la batteria. Riporta le quote in `case/open-crimp.scad`. Stampa **solo una prova d’ingombro**: inserisci i componenti senza alimentarli e prova entrambi i cavi USB e l’interruttore. Niente pressione su sensore o LiPo; cella e attacchi metallici devono portare tutto il carico, non la plastica.

![Idea opzionale: finestra fumé con LED spento e acceso](case/capsula-fume.png)

**Batteria per ultima.** Non seguire ancora il cablaggio LiPo dell’handoff: il TP4056 è un caricatore, non un regolatore a 5 V. Prima verifica la corrente di carica ammessa dalla tua cella (non presumere che accetti 1 A), la regolazione della SuperMini sull’intero intervallo della LiPo e l’isolamento fra USB e batteria. Fino a quella verifica continua via USB soltanto. Finestra, LED e schermo possono aspettare.
