# open-crimp — handoff

Per iniziare: [guida breve illustrata](GUIDA.md).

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
| Diodo Schottky 1N5817/1N5819 | es. [Amazon B089P1TKNV](https://www.amazon.it/dp/B089P1TKNV) | **da comprare** |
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

### Alimentazione — ipotesi non validata, non cablare

Prima prova solo da USB, senza batteria. Verifiche necessarie nella [guida](GUIDA.md).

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

**Due dispositivi, due celle diverse** (la WH-C06 probabilmente ha un altro sensore):

| Cella | Scatola | Studi di forma |
|---|---|---|
| Bilancia gru Amazon, misurata ([quote](case/cella-quote.svg)) | `case/open-crimp.scad` | `case/mockups-gru.scad` (A/B/C/D), `case/capsula-fume-gru.scad` |
| WH-C06, da misurare (valori tipo WH-C07) | `case/open-crimp-wh-c06.scad` | `case/mockups.scad` (A/B/C), `case/capsula-fume.scad` |

**Requisito principale: deve essere il più piccola possibile.** Ogni scelta (posizione dei moduli,
batteria, interruttore, attacchi) va fatta per ridurre l'ingombro. Riferimento da battere: Crimpdeq V4
89.2 × 64.6 × 27.6 mm.

Vincolo chiave: i **fori della cella** (dove passano i moschettoni). Se la scatola racchiude tutta la
cella, servono due tubi passanti attorno ai fori e i moduli non ci stanno tra i tubi → scatola larga
come il Crimpdeq. Proposta più compatta: **scatola solo sulla parte centrale** della cella (zona strain
gauge), con le estremità forate che escono fuori. Moduli tutti su un solo strato sopra la cella:
batteria + KCD11 nella zona alta, SuperMini + ADS1220 + TP4056 nella zona bassa.
Bozza attuale (`open-crimp.scad`): 70,5×52 mm (76,5×58 con colonnine), **due altezze**: 18,5 mm sopra batteria + KCD11
(29,5 mm verso i fori Ø6), 13,5 mm sul resto. Perni nei fori Ø6, lunghezza totale = cella.
Fissaggio robusto (porta in giro, urti): tasche a misura + spugna compressa dal coperchio,
ponticello avvitato sulla SuperMini (spinta cavo USB), VHB sotto ADS1220/TP4056, batteria in tasca
chiusa, colla a caldo come rinforzo sulle saldature, prova di scuotimento. Dettagli in GUIDA.md.
Processo: misure cella → OpenSCAD parametrico nel repo → stampa di prova → correzioni.
Riferimento: progetto MakerWorld che riusa la cella WH-C06
https://makerworld.com/en/models/1463876-tindeq-force-board-alternative-weiheng-wh-c06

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
2. Misure moduli all'arrivo (SuperMini ~22.5×18 mm, TP4056, ADS1220).
3. Decidere: stampante propria o servizio; disegno a mano o OpenSCAD generato partendo da
   [crimpdeq-case](https://github.com/crimpdeq/crimpdeq-case) (riferimenti: WH-C07 80×40×4 mm,
   fori Ø17; batteria 10×25×30; foro KCD11 15×10 mm; finestra LED 0.4 mm in PLA chiaro).

## Riferimenti

- Libro: https://book.crimpdeq.com
- Firmware: https://github.com/crimpdeq/crimpdeq-firmware
- PCB: https://github.com/crimpdeq/crimpdeq-pcb
- Case: https://github.com/crimpdeq/crimpdeq-case
- Libreria JS dispositivi (Tindeq, WH-C06, ...): https://github.com/Stevie-Ray/hangtime-grip-connect
