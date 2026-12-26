# open-crimp — handoff

Per iniziare: [guida breve illustrata](GUIDA.md). Montaggio passo per passo con controlli: [MONTAGGIO.md](MONTAGGIO.md).

Dinamometro Bluetooth per arrampicata, fai-da-te, basato su [Crimpdeq](https://book.crimpdeq.com)
(open source, compatibile Tindeq Progressor / Frez). Obiettivo: oggetto **il più piccolo possibile**, **alta frequenza**
(fino a 1000 campioni/s), collegabile alla **mia app**.

## Decisioni prese

- **Niente PCB Crimpdeq V4** (va fatto produrre, min 5 pz). Scritto a Sergio Gasquez
  (sergio.gasquez@gmail.com), in attesa di risposta.
- **Versione fai-da-te**: ESP32-C3 SuperMini + modulo ADS1220 + TP4056 + LiPo. Stesso ADC della V4
  → firmware Crimpdeq **v4.x ufficiale**, in teoria senza modifiche (da verificare).
- **Niente HX711**: max 80 Hz.
- **Niente ESP32-C3-DevKit-RUST**: costi di importazione AliExpress alti → SuperMini da Amazon.it.
- **Cella**: riuso quella della bilancia da gru 300 kg (Amazon B0B857KMKZ). La WH-C06 (300 kg, d50g,
  Bluetooth, funziona già con Frez) resta come riserva / secondo dispositivo.
- **Attacchi**: cordino nei fori Ø16 della cella, niente grilli → attorno ai fori basta poco spazio.

## Acquisti

| Pezzo | Dove | Stato |
|---|---|---|
| ESP32-C3 SuperMini ×4 | [Amazon B0DGX59RJL](https://www.amazon.it/dp/B0DGX59RJL) | comprato |
| TP4056 USB-C con protezione ×6 | [Amazon B0FQBRN394](https://www.amazon.it/dp/B0FQBRN394) | comprato |
| LiPo 102530 3.7 V 700 mAh ×2 | [Amazon B0DPRWP48D](https://www.amazon.it/dp/B0DPRWP48D) | comprato |
| Interruttore KCD11 2 pin 10×15 mm ×12 | [Amazon B0GT1DY4MY](https://www.amazon.it/dp/B0GT1DY4MY) | comprato |
| Modulo ADS1220 ×3 (variante **ADS1220**, non ADS1120) | [AliExpress 1005013069925333](https://it.aliexpress.com/item/1005013069925333.html) | comprato |
| Viti M2×12 autofilettanti a testa svasata ×4 (per plastica) | qualsiasi | **da comprare** |
| Spugna morbida adesiva 1 mm (poliuretano/neoprene morbido) | qualsiasi | **da comprare** |
| Diodo Schottky 1N5817/1N5819 | es. [Amazon B089P1TKNV](https://www.amazon.it/dp/B089P1TKNV) | **da comprare** |
| Filtro ingresso ADC come la V4, **SMD 1206**: 2× 1 kΩ, 1× 10 Ω, **C0G/NP0** 1× 10 nF, 2× 1 nF, 2× 22 pF, più 1× 1 µF (X7R/X5R ≥10 V); millefori 5×5 fori | qualsiasi assortimento 1206 (verificare C0G) | dopo la prova del rumore; disegno [case/filtro-blueprint.png](case/filtro-blueprint.png) |
| LED WS2812B su PCB 10 mm (opzionale) | es. [Amazon B0DRJMGT9C](https://www.amazon.it/dp/B0DRJMGT9C) o AliExpress | opzionale |
| Filo silicone 24–26 AWG, guaina | — | se mancano |

Attrezzi: saldatore, stagno, multimetro.

## Collegamenti

Pin presi da `crimpdeq-firmware/src/main.rs` (v4): SPI ADS1220 su GPIO5/4/3/1/0, LED WS2812 su GPIO2,
MAX17048 (non presente) su GPIO6/7, alert GPIO10.

### ADS1220 → SuperMini

| ADS1220 | SuperMini |
|---|---|
| SCLK | GPIO5 |
| DIN | GPIO4 |
| CS | GPIO3 |
| DOUT | GPIO1 |
| DRDY | GPIO0 |
| VCC | 3.3V |
| GND | GND |

### Cella → ADS1220 (come la V4: raziometrico + low-side switch)

| Cella | ADS1220 |
|---|---|
| E+ (rosso) | 3.3V **e** REFP0 |
| E− (nero) | AIN3 **e** REFN0 |
| S+ (verde/blu) | AIN0 |
| S− (bianco) | AIN1 |

Colori non garantiti: verificare col multimetro.

### Alimentazione (dopo la prova al banco: [MONTAGGIO.md](MONTAGGIO.md) fase C, [schema](case/cablaggio-alimentazione.png))

- SuperMini: il pin 5V è la VBUS della presa USB (nessun diodo in mezzo) → **diodo 1N5819 obbligatorio**.
- LiPo B0DPRWP48D: carica massima 1C = 0,7 A (inserzione). TP4056 di serie 1 A (R3 = 1,2 kΩ) → **R3 da 3,3 kΩ** (~0,36 A).
- Carico su OUT+/OUT− (dopo la protezione), mai su B+/B−.

```
LiPo + / − → TP4056 B+ / B−
TP4056 OUT+ → interruttore → diodo 1N5819 (riga verso SuperMini) → SuperMini 5V
TP4056 OUT− → SuperMini GND
```

- Ricarica: USB-C del **TP4056**. Flash firmware: USB-C della **SuperMini**.
- Il diodo impedisce che i 5 V USB della SuperMini finiscano sulla batteria.
  **Senza diodo: collegare l'USB della SuperMini solo con interruttore spento.**
- Controllare polarità batteria (connettore PH2.0) col multimetro prima di collegare.

### LED di stato (opzionale)

| WS2812B | SuperMini |
|---|---|
| 5V/VCC | 3.3V |
| GND | GND |
| DIN | GPIO2 |

Blu = in attesa, verde = connesso, spento = sleep/off. Alternativa gratis: foro sopra il LED rosso
di alimentazione della SuperMini (non distingue sleep).

## Firmware

1. Scaricare `crimpdeq-merged.bin` dall'ultima release **v4.x** di
   [crimpdeq-firmware](https://github.com/crimpdeq/crimpdeq-firmware/releases).
2. Flash da browser con [esp.huhn.me](https://esp.huhn.me): `Erase` (solo la prima volta), file a `0x0`.
   Aggiornamenti successivi: `crimpdeq.bin` a `0x10000` (l'erase cancella la calibrazione).
3. Calibrare con [app.crimpdeq.com](https://app.crimpdeq.com) (Chrome/Edge, Web Bluetooth):
   zero + almeno un peso noto vicino al carico massimo.

Note:
- Non testato su SuperMini + modulo ADS1220. Se non va: leggere i log via USB
  (`DEFMT_LOG=info cargo run --release` dal sorgente, serve `probe-rs`).
- Manca il MAX17048: niente % batteria nell'app, niente spegnimento per batteria scarica.
  Il firmware non dovrebbe bloccarsi (lettura che fallisce → `None`).
- Dopo inattività va in deep sleep: si sveglia solo spegnendo/riaccendendo l'interruttore.
- GPIO2 è un pin di strapping; il WS2812 non lo forza, la Rust board Espressif usa lo stesso schema.

## Protocollo BLE (Tindeq Progressor + estensioni Crimpdeq)

- Service `7e4e1701-1ea6-40c9-9dcc-13d34ffead57`
- Data (notify) `7e4e1702-1ea6-40c9-9dcc-13d34ffead57`
- Control (write) `7e4e1703-1ea6-40c9-9dcc-13d34ffead57`

Comandi (byte 0 = opcode):

| Opcode | Comando |
|---|---|
| `0x64` | tara |
| `0x65` | avvia misura |
| `0x66` | ferma misura |
| `0x6F` | tensione batteria |
| `0x75 lo hi` | imposta frequenza (u16 LE: 20, 45, 90, 175, 330, 600, 1000), a misura ferma, persistente |
| `0x76` | leggi frequenza |

Notifiche: `[tipo, lunghezza, payload...]`. Tipo `0x01` = pesi: coppie `float32 kg` + `uint32 µs`,
little-endian, fino a 30 campioni per pacchetto. Default 175 Hz.

Esempio Web Bluetooth minimo:

```html
<button id="go">Connetti</button> <button id="tare">Tara</button>
<h1 id="kg">--</h1>
<script>
const SVC  = '7e4e1701-1ea6-40c9-9dcc-13d34ffead57';
const DATA = '7e4e1702-1ea6-40c9-9dcc-13d34ffead57';
const CTRL = '7e4e1703-1ea6-40c9-9dcc-13d34ffead57';
let ctrl;
go.onclick = async () => {
  const dev = await navigator.bluetooth.requestDevice({ filters: [{ services: [SVC] }] });
  const svc = await (await dev.gatt.connect()).getPrimaryService(SVC);
  ctrl = await svc.getCharacteristic(CTRL);
  const data = await svc.getCharacteristic(DATA);
  data.addEventListener('characteristicvaluechanged', e => {
    const v = e.target.value;
    if (v.getUint8(0) !== 0x01) return;
    for (let i = 2; i + 8 <= v.byteLength; i += 8) kg.textContent = v.getFloat32(i, true).toFixed(2) + ' kg';
  });
  await data.startNotifications();
  await ctrl.writeValue(Uint8Array.of(0x65));
};
tare.onclick = () => ctrl?.writeValue(Uint8Array.of(0x64));
</script>
```

## Idee opzionali

- **Schermino OLED** (da valutare): SSD1306 0.91" 128×32 (~38×12 mm) o 0.96" 128×64, I2C.
  Collegamento: VCC→3.3V, GND→GND, SDA→GPIO6, SCL→GPIO7 (bus I2C già configurato dal firmware per il
  MAX17048 assente). Richiede **modifica del firmware in Rust** (task che mostra peso/picco).
  Contro: consumo e ingombro in più.

## Scatola — prossimo passo

**Da fare prima della stampa definitiva:** analisi automatica degli spessori minimi dei pezzi (vedi [case/REVISIONE.md](case/REVISIONE.md)).

**Due dispositivi, due celle diverse** (la WH-C06 probabilmente ha un altro sensore):

| Cella | Scatola | Studi di forma |
|---|---|---|
| Bilancia gru Amazon, misurata ([quote](case/cella-quote.svg)) | `case/open-crimp.scad` | `case/mockups-gru.scad` (A/B/C/D), `case/capsula-fume-gru.scad` |
| WH-C06 "BX", misurata ([quote](case/cella-wh-c06-quote.svg)) | `case/open-crimp-wh-c06.scad` (bozza dalla versione slitta) | `case/mockups.scad`, `case/capsula-fume.scad` (vecchi, cella stimata) |

**Requisito principale: deve essere il più piccola possibile.** Ogni scelta (posizione dei moduli,
batteria, interruttore, attacchi) va fatta per ridurre l'ingombro. Riferimento da battere: Crimpdeq V4
89.2 × 64.6 × 27.6 mm.

Vincolo chiave: i **fori della cella** (dove passano i moschettoni). Se la scatola racchiude tutta la
cella, servono due tubi passanti attorno ai fori e i moduli non ci stanno tra i tubi → scatola larga
come il Crimpdeq. Proposta più compatta: **scatola solo sulla parte centrale** della cella (zona strain
gauge), con le estremità forate che escono fuori.

### Scatola attuale (`case/open-crimp.scad`)

**Revisione, controlli, ordine di montaggio e alternative: [case/REVISIONE.md](case/REVISIONE.md).**

**Proposta sottile**: `case/open-crimp-sottile.scad` (slitta + LiPo 602535 da 6 mm, 500 mAh): 72 × 57 × 17,2 → 15,7 mm, quasi
piatta; niente posto per il filtro (se la prova del rumore lo richiede, usare la versione slitta). Vedi REVISIONE.md.

Variante con interruttore a slitta al posto del KCD11: `case/open-crimp-slitta.scad` (SS12D00G3, levetta 3 mm, Amazon.it
B0BBMQJZQH, o B0CNQ8VPRW variante G3; con levetta da 4 mm basta `sw_lever = [1.5, 4, 2.0]`). Levetta a filo in una nicchia sul
fianco, spigoli morbidi anche sulla gobba, **filtro d'ingresso su millefori 5×5 fori (12,7 × 12,7 mm), SMD 1206, sotto l'ADS1220** (rialzato: 7 mm liberi, filtro ~4,6). Disposizione piazzola per piazzola: [case/filtro-blueprint.png](case/filtro-blueprint.png), sorgente `case/filtro/` (`python3 layout.py` controlla nodi e piazzole).
Stesse misure esterne.

![Scatola a onda sulla cella](case/open-crimp.png) ![Disposizione interna](case/open-crimp-dentro.png)

- **69 × 57 mm**, a **onda**: 21,2 mm sopra batteria + KCD11, scende con una curva a S fino a 15,7 mm nella coda. Pareti 2,5 mm, piano 1,5 mm.
  Spigoli superiori più stretti sulla gobba (2,5 mm, serve il fianco dritto per il KCD11) e più morbidi in coda (4,5 mm).
- Pianta, da -X (lato fori Ø6) a +X: nella gobba batteria (fianco -Y), ADS1220 (+Y, all'estremo, sopra l'uscita dei fili
  della cella) e KCD11 (+Y, in mezzo); in coda TP4056 (-Y) e SuperMini (+Y), **le due USB-C sulla faccia di coda**.
  Antenna SuperMini a ~19,5 mm dall'ADS1220. Fili batteria → TP4056 corti: le piazzole B+/B− sono di fronte alla batteria.

- Fissata alla cella **solo dal lato -X**: perni nei fori Ø6 + passaggio stretto (0,2 mm). Lato +X passaggio largo:
  la zona che flette resta libera.
- Pezzi stampati: **base** (fondo + perni + bordino di centraggio), **coperchio** chiuso da **4 viti M2×12 autofilettanti a testa
  svasata** da sotto (come Crimpdeq; torrette allungate accanto alla cella), **piano** da 1 mm sopra la cella (su perni nei fori Ø6 e
  colonnine nelle tacche, che non toccano la piastra) e **una piastrina a due fori** da 0,5 mm nominali (`part="rondelle"`),
  fra cella e piano, solo sul lato fisso. La giunzione del guscio è alla quota del piano. Le aperture USB e della levetta
  sono a U per montare il coperchio dall’alto. SuperMini e TP4056 hanno fermi laterali dietro le prese e tamponi superiori.
  Schede e batteria vanno provate con la spugna effettiva: il coperchio deve chiudersi senza forzare.
  Nessun adesivo, nessun contatto con la cella: altezze sulla piastra in ECHO.
  Stampa: base sul fondo e piano piatto, senza supporti; coperchio con l'apertura sul piatto e supporti ad albero dentro.
- **Fili** modellati come tubi (26 AWG 1,4 mm; fasci 2,5–3 mm) lungo i percorsi: cella → ADS1220 da sotto; ADS1220 → SuperMini
  nel corridoio centrale (GPIO5 lungo il fianco +Y); batteria → TP4056 sopra la battuta; TP4056 OUT+ → KCD11 →
  diodo 1N5819 → SuperMini 5V e OUT− → GND nel corridoio. Verificati contro scatola, piano, componenti e cella
  (`part="check_fili"`: fili contro componenti e cella, deve essere vuoto).
- `part="check"` deve dare un oggetto **vuoto**: nessun componente e nessun filo tocca la scatola. Da rifare a ogni modifica
  (usa il calcolo esatto anche con F5: ~10 s; l'anteprima normale mostrerebbe falsi contatti dove cella e USB attraversano le pareti).
- `part="check_pezzi"` deve dare un oggetto **vuoto**: base, piano, rondelle e coperchio non si compenetrano.
- `part="check_montaggio"` deve dare un oggetto **vuoto**: il coperchio si cala dall'alto senza urtare prese, levetta o piano.
  Per questo le aperture USB e la fessura della levetta sono aperte verso il bordo del coperchio (come Crimpdeq) e il piano
  ha un dente sotto ogni presa che chiude la U e la sostiene.

### Stampa e produzione

Da Crimpdeq (`crimpdeq-case`) e dalle guide FDM di Protolabs Network:

- **Prima il pezzo di prova:** `part="coupon"` (coda con USB-C, incastro, piano e colonnine nella tacca, più la finestra
  del KCD11). Si prova su cella e schede vere, poi si correggono le quote, poi la scatola intera.
- **Impostazioni** (come Crimpdeq): strato 0,2 mm, pareti piene da 2 mm (5 perimetri), 5 strati sopra/sotto, riempimento 20%.
  Base e piano senza supporti; coperchio con l'apertura sul piatto e supporti ad albero dentro.
- **Materiale:** PETG (o ASA) per il pezzo definitivo: il PLA si ammorbidisce verso 55–60 °C (auto al sole) ed è fragile
  negli incastri a scatto. Coperchio in colore **chiaro**: il LED si vede attraverso 0,4 mm di plastica.
- **Corrente di carica:** il TP4056 esce a 1 A (R_PROG 1,2 kΩ), troppo per una 700 mAh in una scatola chiusa
  (~1,3 W di calore nel caricatore lineare). Con R3 (R_PROG) da 3,3 kΩ si scende a ~0,36 A. Da fare prima di chiudere.

### Disturbi radio sull'ADC

La Crimpdeq V4 documenta che **la trasmissione BLE entra negli ingressi dell'ADS1220** (commento nello schema
`crimpdeq-pcb/index.circuit.tsx`, issue crimpdeq-tscircuit#23). È lo stesso problema di lennart. Noi:

- ADS1220 lontano dall'antenna (~19,5 mm, KCD11 in mezzo), fili della cella corti e **intrecciati a coppie**
  (E+/E−, S+/S−) che salgono subito sotto l'ADS1220; il fascio SPI passa lontano dai fili della cella.
- **Filtro da replicare sui pin del modulo** (come V4; i moduli CJMCU di solito non ce l'hanno):
  S+ → 1 kΩ → AIN0, S− → 1 kΩ → AIN1; 10 nF C0G tra AIN0 e AIN1; su AIN0 e su AIN1 verso GND 1 nF C0G + 22 pF C0G
  (il 22 pF lavora a 2,4 GHz). Eccitazione: 3V3 → 10 Ω → E+/REFP0, con 1 µF verso GND. C0G e non X7R (piezoelettrici).
- Con il filtro: S+, S−, E+ della cella al filtro; **niente ponticello AVDD–REFP0** (REFP0 prende il filo dalla piazzola E+ del filtro, dopo i 10 Ω); E− resta su AIN3 con ponte AIN3→REFN0.
- Prova: rumore a vuoto con app connessa (BLE attivo) contro solo USB. Se è uguale, il filtro si può lasciare per dopo.

**Misure sul BX, 25–26/12/2026 (1000 SPS, +9 dBm salvo dove indicato):** due problemi distinti.

- **Buchi e disconnessioni = poco margine radio.** Si perdono sempre blocchi interi da 30 campioni e mancano già
  all'ingresso del PC (btmon), non in Chrome. Nel punto di prova RSSI ~−76 dBm; sotto ~−81 iniziano i ritardi.
  Un cavo USB **con l'altro capo libero** porta a −69,5 dBm e tolto torna a −76,7 (stessa registrazione, 2M):
  piano di massa dell'antenna SuperMini insufficiente. **Confermato il 26/12 ore 02:28–02:31** (batteria, 2M, sensore fermo,
  `open-crimp-monitor-20261226-022757`): senza cavo −86 dBm, 40 buchi in 47 s; cavo libero −71/−72 dBm, zero buchi in quasi 2 min;
  tolto il cavo −85 dBm, crisi subito e disconnessione 0x08 dopo ~35 s. Sotto ~−84 dBm la radio non smaltisce i 33 pacchetti/s.
  Correzione da provare: filo isolato da 31 mm sul pin G, verso il lato USB; poi modifica dell'antenna su una scheda di scorta.
- **Picchi = alimentazione a batteria (ipotesi forte, catena da misurare).** Campioni oltre +0,20 kg a riposo:
  batteria 2–4 %, batteria + cavo libero 2,4 %, USB PC/caricatore 0,2–0,5 %, **power bank 0,07 %**.
  Tensioni sotto Record: LiPo 4,04 V → pin 5V 3,73 V → 3V3 **3,27 V** (CSV `26-01-08-45`, picchi ~3 %); con power bank
  3V3 **3,31 V** (`26-01-12-25`, 0,16 %; `26-01-00-33`, 0,07 %). Il regolatore è in dropout: 0,31 V persi soprattutto nel 1N5817.
  Da provare: batteria appena carica; poi diodo ideale (es. LM66100, 1,5–5,5 V) al posto del 1N5817.
  Alternativa economica da provare: 10 Ω in serie a 3V3 → DVDD e 220–470 µF tra DVDD e DGND sul modulo ADS1220.
  Sintesi e passi: [`firmware/radio-test/report-2026-12-26.html`](firmware/radio-test/report-2026-12-26.html).
  **Prove del 26/12 pomeriggio:** massa `G` scavalcata con un filo (`26-12-56-06`): nessun effetto, 2,3 % costante → saldatura buona.
  **1N5817 scavalcato a mano più volte (`26-12-59-43`): nei contatti i picchi spariscono** (0,06 %, σ 0,062 kg, come col power bank),
  senza contatto tornano subito al 2,2 %. Causa confermata: tensione persa nel diodo, regolatore SuperMini senza margine.
  Senza diodo l'USB della SuperMini con interruttore ON manda 5 V alla LiPo: serve un blocco alternativo o un cavo dati senza 5 V.
  Il margine torna a mancare quando la LiPo scende verso ~3,75 V: da misurare.
- **Riferimento Crimpdeq V4** (`crimpdeq-pcb/index.circuit.tsx`): batteria → P-MOSFET DMG3415U (spento se c'è VBUS), Schottky solo
  sul lato USB, buck SY8088 a 3,31 V con duty 100 %; antenna del modulo ESP32-C3-MINI-1 a sbalzo fuori dal PCB, piano di massa intero.
- **Antenna SuperMini:** modifica nota con filo da 31 mm saldato sull'antenna ceramica, +6…10 dB in Wi-Fi
  ([Neufeld](https://peterneufeld.wordpress.com/2025/03/04/esp32-c3-supermini-antenna-modification/)); da provare su una scheda di scorta.
- Rumore di fondo ~0,07 kg a 1000 SPS e ~0,027 a 175, uguale con ogni alimentazione. +3/0 dBm riduce i picchi ma toglie margine.
- 1M regge un po' meglio di 2M, ma nel punto critico cade anche 1M. Firmware di prova: [`firmware/radio-test`](firmware/radio-test/README.md).

### Misure componenti

Dalle inserzioni (immagini quotate), da verificare col calibro all'arrivo.

| Pezzo | Misure (mm) | Note |
|---|---|---|
| SuperMini | PCB 22,52 × 18 × 1,0; USB-C alta 3,26, sporge ~1,9 | sotto niente componenti; antenna sul lato opposto alla USB |
| TP4056 USB-C + protezione | PCB 28 × 17,3 × 1,2; USB-C alta 3,26, sporge ~1,5–2 | sotto niente; IN vicino alla USB, B+/B−/OUT sul lato opposto |
| ADS1220 (viola, CJMCU) | PCB 20 × 22 × 1,6; componenti 1,2 | 2 file da 8 pin sui lati da 20 mm; l'inserzione dice I2C ma è SPI |
| LiPo 102530 700 mAh | 32 × 25 × 10 ±0,5, protezione inclusa | **senza connettore**: fili nudi da saldare; i pouch si gonfiano |
| KCD11 10×15 | cornice 15,1 × 10,5 × 1,5; foro 13,8 × 9,0; corpo 13,6 × 8,7 | dietro il pannello: corpo 9,5, con terminali 16; bilanciere +2,8 |

Fissaggio come la Crimpdeq (V3: batteria stretta su appoggi fuori dalla cella): piano su perni della base, componenti nelle tasche, coperchio che stringe; niente preme
sulla cella, quindi niente derive. Dettagli in GUIDA.md.
Processo: misure cella → OpenSCAD parametrico nel repo → stampa di prova → correzioni.
Riferimento: progetto MakerWorld che riusa la cella WH-C06
https://makerworld.com/en/models/1463876-tindeq-force-board-alternative-weiheng-wh-c06

### Cella WH-C06 (marcata "BX") — [quote](case/cella-wh-c06-quote.svg)

Sensore diverso dalla bilancia gru: piastra con **due tagli trasversali** da fianchi opposti (a "S"), estensimetri nel ponte
centrale sotto la resina. Fissata alla scocca con 2 viti + rondella dal lato dei fori piccoli. Fili (dalle sigle sulla
scheda WH-C06S V10): **rosso E+, nero E−, bianco S−, blu/verde S+**.

| Cosa | Misura |
|---|---|
| Piastra | 133 mm punta–punta; 125,3 mm lungo il fianco; larghezza 45,0; solo metallo 4 mm |
| Fori grandi | Ø16,34; dal bordo del foro alla punta bombata 7 → centro a 15,17 dalla punta. Dal bordo al fianco lungo: 14,4 (interpretazione della quota trasversale); con foro centrato su 45 il nominale è 14,33. Non determinano la posizione dei quattro appoggi. |
| Fori piccoli (viti) | Ø6,2; esterno–esterno 31,2; interno–interno 18,82 → interasse 25,01 (media delle due quote). Dal bordo del foro più vicino al primo taglio: 14,5. |
| Rientranze | Mezzifori Ø7,7. Sul fianco del primo taglio: spigolo sinistro → mezzoforo 18,84; mezzoforo → primo taglio 19,3; primo taglio → mezzoforo destro 45,47. Sul fianco opposto: mezzoforo sinistro → secondo taglio 47,3; secondo taglio → mezzoforo destro 17,57; mezzoforo destro → spigolo destro 20,8. Distanze tra i bordi più vicini. |
| Tagli | Da fianchi opposti. Bordo vicino del primo taglio a 45,66 dallo spigolo (non dalla punta). Entrambi larghi 6 e profondi 24,5 fino al punto estremo; tra i bordi più vicini 22,22. |
| Resina | Bianco lato fili: sporge **almeno 1,5 mm** dal metallo. Sotto: 0,5 mm. Altezza massima lato fili da verificare. |

**Verifica quote (mm):** 18,84 + 7,7 + 19,3 = 45,84, contro 45,66 diretti. Se gli spigoli sinistri sono allineati, il bordo destro del secondo taglio è a 79,88 da sinistra (45,66 + 6 + 22,22 + 6). Fino allo spigolo destro restano 45,42 su 125,3, mentre 17,57 + 7,7 + 20,8 = 46,07. Misura diretta precedente: 45,7. Nuova indicazione «46 invece di 47,7»: riferimento da confermare (47,7 non compariva nel rilievo). Non usata per posizionare perni o listelli. [Foto quotata](case/cella-wh-c06-quote.png).

**BX + KCD11 a bilanciere:** [kit STL](stl/open-crimp-bx-kcd11/), `case/open-crimp-bx-kcd11.scad`. Base, piastrina e viti M2×14 comuni alla BX a slitta; niente filtro. Deck da 1,5 mm con spine e canale fili BX, coperchio da 2,5 mm nominali con sede KCD11 da 13,8 × 9 mm alzata per liberare il bordino della base. Al montaggio nominale i vecchi STL standard rinforzati interferiscono con la base BX (deck 5,59 mm³, lid 2,11 mm³); con i due nuovi STL nessuna sovrapposizione di volume. Verifica fisica ancora necessaria.

**Prototipo BX/WH-C06 (slitta):** nuova base, distanziale doppio da 3 mm (`rondelle`) e 4 autofilettanti svasate M2×14. Deck e lid BX precedenti riutilizzabili: confronto dei solidi STL senza differenze di volume. Scocca 69 × 57 × 25,2 mm massimi. Listelli da 2,6 nei due tagli da 6; nessun appoggio nei mezzifori. Spazio metallo–piano 3 mm: per mantenere 0,5 mm liberi, resina e fili insieme devono sporgere al massimo 2,5 mm, salvo il canale fili. Fondo a 1 mm dal metallo: 0,5 liberi sotto la resina. Provare senza batteria e senza carico: nessuna pressione sulla zona sensibile; se non entra senza forzare, fermarsi. Nessun collaudo fisico.

Verifica: progetto MakerWorld 1463876 (scatola 58,5 × 94 × 28 che tiene l'elettronica WH-C06). Dal suo STL: perni Ø5,5 nei fori piccoli
a 25,16 tra i centri, 5,35 verso il centro rispetto alle torrette nelle rientranze (79,15 tra le rientranze); passaggio piastra alto 5,5.

### Precedente con la stessa cella: [lennart-goetz/diy_tindeq](https://github.com/lennart-goetz/diy_tindeq)

Stessa piastra (fori ad anello, tacche sotto la scatola), HX711 + ESP32-S3 su PCB propria, TP4056, LiPo.
Quote ricavate dal suo `hangboard_case.stl` (scatola aperta sopra + coperchio piatto 4 mm incollato):

- Scatola 82 (lungo la cella) × 55 × 24 mm, pareti e fondo 2,5 mm. Copre la parte centrale, fori fuori:
  tra scatola e bordo del foro restano ~3,5 mm. Lui usa **corde** nei fori, non grilli.
- Passaggio cella nelle due pareti di testa: **47 × 5 mm** (cella 46 × 3, +1 mm in larghezza), a filo del fondo:
  la piastra appoggia direttamente sul fondo. Conferma la nostra larghezza 46.
- Nessun altro fissaggio alla cella: la scatola sta su per i due passaggi stretti. I fori Ø6 restano sotto la scatola, inutilizzati.
- Parete lunga: foro USB 15 × 10, interruttore a slitta con leva in asola 11 × 6 e due viti a 15 mm di interasse.
- Una sola USB (ricarica + programmazione) grazie alla PCB propria. Noi ne abbiamo due (SuperMini + TP4056).

Lezioni sue che valgono anche per noi:
- **Rumore**: i fili della cella formavano un anello vicino all'antenna ESP → misure rumorose. Fili corti,
  intrecciati, lontani dall'antenna della SuperMini.
- **Colla a caldo** sui fili saldati: togliendola ha strappato una piazzola. Usarla solo come rinforzo definitivo,
  non sui prototipi.
- Mancavano LED di stato e di alimentazione: li avrebbe voluti.
- "Pensare di più alla forma": la sua scatola è un parallelepipedo, ingombrante.

Serve:
1. ~~Misure della cella~~ fatto: [case/cella-quote.svg](case/cella-quote.svg) (133×46×3, fori Ø16 a 105,
   ovale 50×25 centrato sopra e sotto, 2 fori Ø6 per i perni della scocca su un solo lato).
2. ~~Misure moduli~~ dalle inserzioni (tabella sopra): verificare col calibro all'arrivo, poi `part="check"`.
3. Decidere: stampante propria o servizio; disegno a mano o OpenSCAD generato partendo da
   [crimpdeq-case](https://github.com/crimpdeq/crimpdeq-case) (riferimenti: WH-C07 80×40×4 mm,
   fori Ø17; batteria 10×25×30; foro KCD11 15×10 mm; finestra LED 0.4 mm in PLA chiaro).

## Riferimenti

- Libro: https://book.crimpdeq.com
- Firmware: https://github.com/crimpdeq/crimpdeq-firmware
- PCB: https://github.com/crimpdeq/crimpdeq-pcb
- Case: https://github.com/crimpdeq/crimpdeq-case
- Libreria JS dispositivi (Tindeq, WH-C06, ...): https://github.com/Stevie-Ray/hangtime-grip-connect
