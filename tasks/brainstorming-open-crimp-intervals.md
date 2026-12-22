# Piano · Open-Crimp × Intervals, un passo alla volta

**Stato: solo brainstorming. Nessuna implementazione autorizzata.**

## Domanda e vincoli

Come arrivare a una funzione o app simile a Tindeq per misurare la forza delle dita, compatibile con l’app locale `~/intervals`? Prima capire che cosa deve passare tra i progetti. Obiettivo: curva completa con timestamp del dispositivo, picco e tempo al picco; verificare fino a 1000 campioni/s nominali, senza confondere frequenza scelta, acquisita e ricevuta.

- Open-Crimp (`baf237c`): SuperMini ESP32-C3, ADS1220, piastra BX. Crimpdeq Rust v4.1.0 è il candidato, non è collaudato su questo montaggio. Il firmware Open-Crimp USB è solo uno strumento diagnostico; la bozza locale `app/measure.mjs` non è una decisione architetturale.
- Intervals (`b0278f3`): Android nativo, Kotlin/Compose, Room, Pixel 8a come riferimento nel design; UI in inglese. Gli schermi e i flussi nuovi richiedono mockup approvati prima di programmare. Non è intervals.icu. Il telefono realmente scelto per l’acquisizione resta da confermare.
- Nessun codice, installazione, flash, commit o push durante questo lavoro. Ogni passo operativo sotto è futuro e soggetto ad approvazione.

## Riscontri e fonti primarie

- [Crimpdeq v4.1.0 — sorgente](https://github.com/crimpdeq/crimpdeq-firmware/tree/v4.1.0/src): `main.rs` usa gli stessi pin ADC di Open-Crimp, ma prevede MAX17048, assente sulla BX; `ads1220.rs` imposta guadagno 128, contro 32 nel banco USB. Il cablaggio nominalmente coincide; i margini prima della saturazione non sono equivalenti. Prima prova solo USB con LiPo fisicamente scollegata, dopo verifica del cablaggio di [MONTAGGIO](../MONTAGGIO.md#b--prova-al-banco-solo-usb).
- [Protocollo firmware v4.1.0](https://github.com/crimpdeq/crimpdeq-firmware/blob/v4.1.0/src/progressor.rs): notifiche tipo `0x01`, campioni `float32 kg` + `uint32 µs` little-endian; tempo del dispositivo, non orario di arrivo BLE. Tara/start/stop seguono il protocollo Progressor; frequenze 20–1000 SPS via estensione Crimpdeq (`0x75`/`0x76`). Compatibilità del protocollo non significa compatibilità con ogni app o frequenza. Gestire in futuro wrap, duplicati e disconnessioni; il firmware può perdere lotti se la coda si satura.
- [Test upstream #103](https://github.com/crimpdeq/crimpdeq-firmware/pull/103): circa 1001 campioni/s dopo la correzione su Android con build **mock**. [Test #108](https://github.com/crimpdeq/crimpdeq-firmware/pull/108): 983 Hz per 30,3 s con impostazione 1000 SPS su **PCB Crimpdeq** e Android. Risultati compatibili, non replicati sulla SuperMini BX o sul nostro telefono. [Datasheet ADS1220](https://www.ti.com/lit/ds/symlink/ads1220.pdf): frequenze nominali. I timestamp permettono di segnalare intervalli anomali, non di certificare tutte le perdite senza confronto con un conteggio indipendente lato dispositivo.
- [Crimpdeq App v4.1.0](https://github.com/crimpdeq/crimpdeq-app/tree/v4.1.0#features) **ha già Live Force, curva, tentativi e funzioni di allenamento**. Live Force esporta ogni campione ricevuto in CSV `time_s,force_kg`. È il motivo per non duplicare subito il client. L’[export dell’app Tindeq](https://tindeq.com/import-to-spreadsheet/) non è da trattare come lo stesso CSV; compatibilità con il suo formato o con Frez fuori dal primo passo.
- Intervals: `~/intervals/docs/DESIGN.md` e `~/intervals/CLAUDE.md` fissano piattaforma e approvazione mockup; `core/src/main/kotlin/app/intervals/core/Journal.kt` contiene `Session` e `LoggedValue`, con valori scalari per serie/round/lato, non trace. `IntervalsRepository.kt` conferma che il ripristino backup sostituisce dati e che FitNotes ha un proprio percorso; Hybrid CSV importa la struttura degli allenamenti. Nessuno è un canale per registrazioni di forza. Il manifest non ha permessi Bluetooth; un import con il [selettore file Android](https://developer.android.com/training/data-storage/shared/documents-files) non richiede un client BLE in Intervals.
- [Web Bluetooth — stato delle implementazioni](https://github.com/WebBluetoothCG/web-bluetooth/blob/main/implementation-status.md) e [Chrome](https://developer.chrome.com/docs/capabilities/bluetooth): Chrome Linux è un target con limiti e flag, non un presupposto di prodotto; contesto sicuro e gesto utente per connessione. [Permessi BLE Android](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions): da gestire solo per l’opzione live. Il timer a schermo spento non implica che la cattura BLE funzioni già in background.

## Confronto delle due ricerche

Entrambe raccomandano di verificare prima l’hardware e di non riscrivere il firmware. Entrambe trovano che Intervals non abbia un import per curve e che servano due contratti distinti, **BLE per cattura** e **dati di sessione per integrazione**.

Sol propone di partire dal CSV upstream; Opus propone un proprio JSON versionato e distingue anche la cattura web come opzione. Opus descrive il client upstream soprattutto come strumento di prova: il README **del tag effettivo** smentisce questo limite e documenta sia allenamento sia il CSV completo Live Force. Quindi: prima **CSV già disponibile**, poi formato interno versionato solo se emergono metadati indispensabili o un secondo produttore/riesportazione. I due numeri sui 1000 SPS provengono invece da prove diverse, una mock e una su PCB reale: non è una contraddizione e nessuno dei due valida il nostro impianto.

| Opzione | Vantaggio | Costo / limite |
|---|---|---|
| Crimpdeq App + CSV, poi import dedicato in Intervals | Curve subito, nessuna nuova app di acquisizione, niente BLE in Intervals | Passaggio manuale; niente misura sincronizzata con il timer |
| Acquisizione BLE direttamente in Intervals | Timer, grafico e diario nello stesso posto; aggancio a serie/round/lato | Nuovi permessi, ciclo connessione e test di latenza; schermo spento da validare a parte |
| App Open-Crimp separata, poi scambio file | Utile se deve vivere anche senza Intervals o su PC | Duplica cattura e interfaccia già esistenti; Web Bluetooth Linux è incerto |

**Raccomandazione:** collaudare un CSV reale con Crimpdeq sul telefono scelto. Se basta consultare la misura dopo la trazione, usare il CSV ufficiale come prima integrazione con Intervals. Se invece vuoi forza **dal vivo durante gli intervalli**, passare a una schermata nativa dentro Intervals, partendo dal mockup e non da una seconda web app. Mantenere Crimpdeq stock se passa il banco; considerare un fork Rust mirato solo a fronte di un problema riprodotto.

## Domande da chiudere

1. **Vuoi vedere e usare la forza mentre scorre il timer, o ti basta collegare la misura al diario dopo?** Serve anche su PC oppure basta il Pixel?
2. In Intervals va visibile la curva completa o bastano picco e tempo al picco con un collegamento al file? A quale sessione/serie/round/lato si associa? Per il primo passo, preferire una scelta esplicita, senza abbinamento per orario.
3. Per il tempo al picco, lo zero dev’essere **inizio della registrazione** o **inizio della trazione** dopo la tara? Sono metriche diverse. Per la trazione concordare soglia, definizione di tentativo e trattamento dei buchi. Prima schermata: una trazione per sessione; più tentativi solo se richiesti.
4. Quali frequenza effettiva, jitter e perdita massima ritieni accettabili? Serve cattura a schermo spento? Non promettere che `1000 SPS` nell’interfaccia equivalga a 1000 campioni/s registrati.

## Passi futuri, in ordine

| Passo | Deliverable | Prerequisiti | Verifica di accettazione |
|---|---|---|---|
| **1. Un banco, una curva** | Log breve e CSV originale di una prova reale tramite Live Force | Via libera; cablaggio verificato, LiPo scollegata, SuperMini + ADS1220 + BX, telefono e due carichi noti usati in sicurezza | Il telefono vede Crimpdeq, la tara è stabile, un peso calibra e un secondo peso verifica entro una tolleranza concordata; nessuna saturazione nel range di prova. Export apribile con `time_s,force_kg`. Se fallisce, isolare ADC/guadagno prima di scrivere UI. |
| **2. Misurare l’acquisizione** | Prove registrate a 175/600/1000 nominali, conti di righe, durata, distribuzione di Δt e buchi | Passo 1; telefono target e metodo di conteggio concordati | Registrazioni ripetute da 30 s; tasso effettivo calcolato da timestamp e righe, non da numero di notifiche; annotare stop o disconnessione. Se disponibile, confrontare con contatore di campioni prodotti dal firmware per la stessa finestra. Senza quello dichiarare qualità parzialmente nota. Alla frequenza alta, se risultati sotto soglia, non chiamarla validata. |
| **3. Concordare il primo flusso** | Un mockup con etichette inglesi e una scelta: import dopo misura oppure live nel player | Una curva reale, decisioni su zero, associazione, conservazione e target | Approvazione esplicita. Una serie nota, ad es. `0 ms → 0 kg`, `10 ms → 2 kg`, `30 ms → 8 kg`, dà picco 8 kg e TTP 30 ms da inizio, oppure 20 ms dal primo campione a soglia ≥2 kg. Mostrare quale definizione si usa e quali registrazioni incomplete non permettono un risultato affidabile. |
| **4A. Se basta post-sessione** | Import additivo del CSV Crimpdeq e anteprima di curva, picco, tempo al picco; associazione manuale secondo mockup | Passi 1–3, un CSV reale come fixture condivisibile | Stesso file importato due volte senza duplicati; CSV vuoto/malformato/non finito rifiutato senza scritture; nessuna modifica alle sessioni esistenti senza conferma. Curva da tutti i campioni, picco calcolato prima di decimare. Nessuna interpolazione che nasconda lacune. |
| **4B. Se serve live** | Prima cattura BLE nativa in primo piano e anteprima con esportazione; aggancio al player solo nel passo successivo | Passi 1–3 con requisito live confermato; permessi Android e mockup approvati | Su Pixel/target, connessione, tara, start, stop e perdita BLE provati; riavviare non mescola le sessioni; la frequenza e le lacune risultano nel report. Parser verificato su più campioni per notifica, timestamp fuori ordine e wrap; niente salvataggi come completi dopo una disconnessione. |
| **5. Solo dopo un pilota** | Se richiesto: associazione live a serie/round/lato, più tentativi, schermo spento o file versionato esportabile | 4A o 4B usato su acquisizioni reali; requisiti e mockup specifici approvati | Eseguire un allenamento campione con entrambe le mani e pause: verificare gli agganci anche con ritardo BLE e riconnessione. Se si introduce un nuovo file di scambio, giro export/import senza perdere traccia, unità e provenienza. |

Per l’import iniziale, mantenere il CSV originale e normalizzare i dati di lavoro in tempi relativi in µs e valori numerici con unità e provenienza esplicite; tenere separati registrazione, qualità e associazione a Intervals. Un CSV da solo può non contenere orario assoluto, firmware o tasso richiesto: non inventarli. Non infilare la curva nei `LoggedValue`; eventuali riepiloghi possono esserlo solo dopo l’accordo sul diario.

## Ricerca eseguita

Due rapporti indipendenti letti e confrontati. Token riportati dal workflow, con campi di cache distinti (non sommati all’input):

| Modello effettivo | Input | Output | Cache read | Cache write |
|---|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | 100 583 | 8 099 | 1 283 922 | 0 |
| `anthropic/claude-opus-5-5:high` | 50 | 16 410 | 1 286 877 | 98 705 |

Nessuna prova fisica o di integrazione è stata eseguita. La sola consegna di questo lavoro è il piano.
