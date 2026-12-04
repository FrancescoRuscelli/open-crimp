# Open-crimp · prima costruzione

**Obiettivo della prima prova:** vedere sul telefono una misura che cambia quando applichi un piccolo peso noto. Per ora bastano la cella della bilancia Amazon, le due schedine e un cavo USB dati. Lascia intatta la WH-C06 che usi con Frez.

### 1 · Apri e misura, senza dissaldare

Togli pile, gancio e carico dalla bilancia. Fotografa dove arrivano i fili sulla scheda originale: devono vedersi le sigle delle piazzole. Misura la piastra (lunghezza, larghezza, spessore), diametro e distanza fra i centri dei fori. Annota anche quanto sporge la copertura del sensore e da dove escono i fili. **Non forare, limare o piegare la cella.**

### 2 · Prima accensione sul tavolo, solo via USB

![Schema della prova: la cella va all’ADS1220, poi alla SuperMini; USB dal PC e Bluetooth al telefono](case/prova-usb.svg)

- Prima di saldare, confronta foto e sigle dei **tuoi** moduli con la tabella ADS1220 nell’[handoff](HANDOFF.md). Verifica alimentazione a 3,3 V, ingressi di riferimento e pin della cella: non fidarti dei soli colori. Se mancano sigle o schema, fermati qui.
- Collega i fili **con USB scollegata**. Lascia scollegati LiPo, TP4056 e LED. Controlla che alimentazione e massa non siano in corto prima di inserire il cavo USB dati nella SuperMini.
- Sulla scheda nuova prova il [firmware Crimpdeq v4.x](https://github.com/crimpdeq/crimpdeq-firmware/releases): `crimpdeq-merged.bin` a `0x0` con [ESP Web Flasher](https://esp.huhn.me). È una prova: questo montaggio non è una V4 ufficiale e la compatibilità non è ancora verificata.

### 3 · Verifica una misura prima di progettare gli incastri

Apri [app.crimpdeq.com](https://app.crimpdeq.com) in Chrome, connettiti e avvia la misura. Prova a vuoto, poi applica un piccolo carico noto **agli attacchi metallici**. Se il valore segue il carico, calibra con zero e un peso noto e controlla con un secondo peso diverso. Se non cambia, verifica i collegamenti prima di calibrare. Non appenderti al prototipo e non usarlo come dispositivo di sicurezza.

### 4 · Prova la scatola, poi decidi la finitura

![Tre proposte di forma: A arrotondata, B sfaccettata, C a capsula](case/mockups.png)

Misura anche le schede ricevute, il corpo del KCD11 con i terminali e la batteria. Riporta le quote in `case/open-crimp.scad`. Stampa **solo una prova d’ingombro**: inserisci i componenti senza alimentarli e prova entrambi i cavi USB e l’interruttore. Niente pressione su sensore o LiPo; cella e attacchi metallici devono portare tutto il carico, non la plastica.

![Idea opzionale: finestra fumé con LED spento e acceso](case/capsula-fume.png)

**Batteria per ultima.** Non seguire ancora il cablaggio LiPo dell’handoff: il TP4056 è un caricatore, non un regolatore a 5 V. Prima verifica la corrente di carica ammessa dalla tua cella (non presumere che accetti 1 A), la regolazione della SuperMini sull’intero intervallo della LiPo e l’isolamento fra USB e batteria. Fino a quella verifica continua via USB soltanto. Finestra, LED e schermo possono aspettare.
