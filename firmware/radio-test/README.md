# Prova Open-Crimp · potenza BLE variabile

Firmware sperimentale per ESP32-C3, basato su [Crimpdeq v4.1.0](https://github.com/crimpdeq/crimpdeq-firmware/tree/v4.1.0). Provato sul BX il 25/12/2026: cambio di potenza confermato, calibrazione intatta dopo il flash. Varia la potenza della **connessione attiva**: 9, 6, 3 o 0 dBm, a misura ferma. Non cambia la potenza di annuncio né salva il valore in flash. A ogni nuova connessione il firmware imposta di nuovo +9 dBm.

## Carica senza cancellare la calibrazione

**Solo sulla SuperMini già preparata con Crimpdeq v4.1.0.** Collegala alla USB-C dati con l’interruttore su OFF. Tieni premuto BOOT, premi e rilascia RESET, rilascia BOOT. Sostituisci `/dev/ttyACM0` se la porta cambia. Se il backup fallisce, fermati.

```sh
ESPTOOL="$HOME/.arduino15/packages/esp32/tools/esptool_py/5.1.0/esptool"
sudo "$ESPTOOL" --chip esp32c3 --port /dev/ttyACM0 --before no-reset --after no-reset \
  read-flash 0x3fe000 0x2000 "$HOME/Downloads/open-crimp-calib-settings-backup.bin"
sudo "$ESPTOOL" --chip esp32c3 --port /dev/ttyACM0 --before no-reset --after no-reset \
  write-flash 0x10000 "$HOME/Downloads/open-crimp-radio-test-c3.bin"
```

Aspetta `Hash of data verified`, poi premi RESET senza BOOT. **Non usare `0x0` né `erase-flash`.** L’immagine contiene solo il programma; non sovrascrive tabella partizioni, impostazioni o calibrazione. Per tornare allo stock, ripeti solo `write-flash 0x10000` con [`crimpdeq.bin` v4.1.0](https://github.com/crimpdeq/crimpdeq-firmware/releases/download/v4.1.0/crimpdeq.bin), già copiato in `~/Downloads/crimpdeq-stock-v4.1.0-app.bin`. Non usare `crimpdeq-merged.bin` per il rollback.

## Prova

1. Apri <http://localhost:8741/?radio-test>, connetti il sensore, chiudi Calibrazione. Apri Console con `Ctrl+Shift+J`.
2. Digita `await radioPower()`; deve restituire `9`. Registra 30 s a riposo a 1000 SPS. Esporta CSV e annota eventuali buchi o disconnessioni dal pannello Health.
3. A registrazione ferma digita `await radioPower(6)`; aspetta `6` dalla scheda e ripeti. Usa poi `3`, `0` e infine `9` di controllo. Nomina i CSV col livello; l’export resta grezzo. In prima battuta usa batteria, stessa scocca, orientamento, distanza e posizione. Poi ripeti i livelli migliori alla distanza reale d’uso.

Scegli il livello più alto che riduce i picchi abbastanza senza peggiorare copertura e continuità (~970+ SPS effettivi, nessun buco nuovo). Il numero confermato è l’impostazione letta dal controller, non una misura RF. Ridurre la potenza non migliora la sensibilità in ricezione e non dimostra che si possa avvicinare l’antenna al metallo.

## Monitor del collegamento

`sudo python3 firmware/radio-test/monitor.py` resta acceso fino a `Ctrl+C`: avvisa a ogni crisi (campioni persi o ritardo oltre 0,4 s) e disconnessione, con RSSI e 1M/2M. Scrivi una nota e premi Invio per segnare un momento, per esempio `cavo dentro`. Salva `eventi.log`, `stato.tsv` e la traccia completa in `~/Downloads/open-crimp-monitor-*/`. Registra **tutto** il traffico Bluetooth del PC. Per rileggere una traccia: `python3 firmware/radio-test/monitor.py --replay FILE.btsnoop`.

## Ricompila

Nel clone di `crimpdeq-firmware` al tag `v4.1.0`, applica `crimpdeq-v4.1.0.patch`. Rust stabile con target `riscv32imc-unknown-none-elf` e `rust-src`; non serve `espup`. Con `espflash` 4.7.0:

```sh
cargo build --locked --release
espflash save-image --chip esp32c3 target/riscv32imc-unknown-none-elf/release/crimpdeq open-crimp-radio-test-c3.bin
```

Protocollo da banco: Control Point `7c` legge, `7c <dBm>` scrive; Data Point risponde `0b 02 <stato> <dBm>`. Stati: 0 OK, 1 argomento invalido, 2 misura in corso, 3 errore o valore non confermato dal controller. Il driver `esp-radio` di questo tag non espone il cambio a caldo: la patch usa l’ABI del controller C3 verificata nel sorgente ESP-IDF 5.5.1 e nel blob linkato. Da rivalidare prima di cambiare versione del driver.
