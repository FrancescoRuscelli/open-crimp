# Open-Crimp USB · primo firmware da banco

Stesso firmware per entrambi i kit BX. Prova **solo USB**: niente batteria, caricatore, diodo o interruttore. Non serve installare Crimpdeq o Arduino IDE.

## Carica sulla SuperMini

1. Chiudi Miniterm (`Ctrl+]`) e collega **solo** la ESP32-C3 SuperMini via USB-C dati.
2. Scarica [`open-crimp-usb-0.1.0-c3.bin`](open-crimp-usb-0.1.0-c3.bin) (su GitHub: **Download raw file**). Apri [ESP Web Flasher](https://esp.huhn.me/) in Chrome o Edge → **Connect**. Se serve la modalità di caricamento: tieni premuto **BOOT**, premi e rilascia **RESET**, poi rilascia **BOOT**.
3. Seleziona il `.bin` a **`0x0`** e premi **Program**, senza fare **Erase**. Questo file unisce bootloader, tabella partizioni e programma per ESP32-C3 con flash da 4 MB. Scriverlo sostituisce il firmware presente. Scollega il flasher; se non parte da solo, premi **RESET** senza BOOT.

Su Linux, se Chrome vede la porta ma non la può aprire, controlla che Miniterm sia chiuso. Se `/dev/ttyACM0` appartiene al gruppo `dialout` e il tuo utente non è nel gruppo: `sudo usermod -aG dialout "$USER"`, poi esci e rientra nella sessione. Non avviare Chrome con `sudo`.

## Verifica

```sh
sudo python3 -m serial.tools.miniterm /dev/ttyACM0 115200
```

Sostituisci `/dev/ttyACM0` se la porta cambia. Con la sola SuperMini, **`Open-Crimp USB | ADS1220 non risponde` è il risultato atteso**: il firmware gira.

Scollega USB, verifica sigle e ponticelli del modulo e collega ADS1220 e cella seguendo [B1–B4 del montaggio](../MONTAGGIO.md#b--prova-al-banco-solo-usb). Poi ricollega USB. Il monitor mostra un riepilogo al secondo:

- `letture/s`: campioni effettivamente letti (ADS1220 impostato a **1000 nominali**). `persi`: fronti DRDY contati senza lettura utilizzabile.
- `media`: valore grezzo; dovrebbe variare quando tiri con le mani e tornare verso il valore iniziale quando lasci. `pp`: differenza fra minimo e massimo nell’ultimo intervallo. `SATURO`: è stato raggiunto un fondo scala.

Compilato per ESP32-C3; **prove fisiche ancora da fare**. Questa versione non registra curve, non converte in kg e non usa Bluetooth.

## Ricompila da sorgente

Con [Arduino CLI](https://docs.arduino.cc/arduino-cli/installation/) e core ESP32 bloccato alla versione usata per il binario. Da root del repository:

```sh
index=https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index --additional-urls "$index"
arduino-cli core install esp32:esp32@3.3.5 --additional-urls "$index"
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc,FlashSize=4M \
  --output-dir /tmp/opencrimp-usb firmware/OpenCrimpUsb
```

Usa il file `OpenCrimpUsb.ino.merged.bin`, non il solo `.ino.bin`. Il download pronto sopra è la stessa immagine senza il riempimento `0xFF` dopo il programma. Il collegamento REFN0–AIN3 è necessario con il riferimento esterno REFP0/REFN0 e l’interruttore interno PSW attivo (vedi [datasheet ADS1220](https://www.ti.com/lit/ds/symlink/ads1220.pdf)).
