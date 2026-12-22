# Piano · Open-Crimp in Intervals: versione minima e funzioni successive

**Stato: solo piano. Nessun codice né mockup modificati in questa fase.**

## Domanda e vincoli

“Usando le app che ci sono in giro sul web, pensiamo a un’app, per ora minimale, più le funzioni che potremmo fare.”

- Deciso: niente app Android separata. Libreria `:opencrimp` dentro `~/intervals` + schermate in `:app`; uso senza Intervals affidato a una PWA futura ([piano moduli](brainstorming-intervals-opencrimp-module.md)).
- Intervals è un **timer** per hangboard/HIIT: serie per lato, round, `LoggedValue` scalari, diario, Progress/records. Regole: mockup approvati prima di programmare, UI in inglese.
- Sensore: Crimpdeq v4.1.0 stock, fino a 1000 SPS (≈980 effettivi su PC), una sola connessione. **Non ancora calibrato con pesi noti**; batteria non affidabile; nessuna prova sul Pixel 8a.
- Obiettivi dell’utente: forza in diretta durante gli intervalli, curva nel diario, picco e tempo al picco, picchi esplosivi.

## Cosa fanno le app esistenti (fonti primarie)

| App | Funzioni rilevanti |
|---|---|
| [Tindeq Progressor](https://tindeq.com/clinic/) | Picco/MVC per mano con %BW, RFD (20–80% e finestre 100–1000 ms), Repeaters con target e media/picco per rep, endurance, export CSV/PDF; il [sensore](https://tindeq.com/product/progressor/) campiona a **80 Hz** |
| [Frez](https://www.frez.app/en/features/live-data) | Live con soglia d’inizio 2 kg e ultimi 5 s; [target zone](https://www.frez.app/en/features/force-targets) colorate; [dyno workout](https://www.frez.app/en/features/dyno-workouts) in cui la trazione fa partire il timer e la perdita BLE non ferma il riposo; [RFD](https://www.frez.app/en/features/rfd) con onset a soglia e “Time to max”; [storico, %BW e delta L/R](https://www.frez.app/en/features/measurement-results) |
| [Crimpdeq App v4.1.0](https://github.com/crimpdeq/crimpdeq-app/tree/v4.1.0) | Live force; tentativo = sopra 2 kg, fine dopo 0,2 s sotto; picco RFD su base ≥ 50 ms contro il rumore ADC; CSV `time_s,force_kg`; benchmark 5 s; workout OpenGrips; il workout prosegue se la BLE cade |
| [Climbro](https://climbro.com/how-it-works/) | Zona live, test max/RFD/continui/intermittenti, piani; [Pro](https://climbro.com/coaches/) per mano singola con CSV |
| [Grip Connect](https://stevie-ray.github.io/hangtime-grip-connect/), [Griptonite/Grippy](https://griptonite.io/grippy/) | Live, picco, media; più dispositivi; feedback di forza sul timer |

Metodo: [Maffiuletti et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4875063/) per l’RFD: campionamento ≥ 1 kHz, onset a soglia bassa o relativa al rumore, filtraggio minimo, scartare pre-tensione e contromovimento. **Tempo al picco ≠ RFD.** Critical force: protocollo dedicato 7:3 s all-out ([Giles et al.](https://eprints.glos.ac.uk/8771/)); in una [prova di affidabilità](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449326/) la forza finale ha CV 21%, il picco 5,6%. Non è la media di un workout qualsiasi.

## Confronto delle due ricerche

**Concordano:** la versione minima **registra la forza dentro il timer esistente**, senza un secondo trainer: card sensore opzionale + tara, forza live e picco della hold nel player, curva salvata per hold, picco e tempo al picco nel diario. Curva grezza sempre conservata: RFD, target, %BW, L/R si ricavano dopo. Timer indipendente dal sensore; disconnessione = registrazione incompleta. Da evitare: piani adattivi, giochi, multi-dispositivo, timer comandato dal sensore nella prima versione.

**Divergenze e verifiche:**
- Sol attribuisce “non per allenarsi” al **sito** Crimpdeq; Opus al **README**. Verificato: lo dice [crimpdeq.com](https://crimpdeq.com/); il README v4.1.0 invece descrive anche le funzioni di allenamento. Ha ragione Sol; non cambia la decisione.
- Solo Opus segnala che `LoggedValue` **non ha l’indice di ripetizione** (verificato in `Journal.kt`; `LetGo` ce l’ha). Nei repeaters (Repeat ×6 nello stesso round) un picco salvato come `LoggedValue` si sovrapporrebbe. **Decisivo:** metriche di forza in una tabella propria per **round + ripetizione + lato**, non nei `LoggedValue`.
- Opus propone anche un picco smussato (media 5–10 ms) accanto al grezzo e un’etichetta “uncalibrated”; Sol mette l’export CSV tra le funzioni successive, Opus già nella versione minima. Scelta: CSV nella versione minima (costa poco, valida le metriche); picco smussato solo se i CSV reali mostrano spike.

## Raccomandazione · versione minima

1. **Prima del workout:** card “Force sensor” opzionale, Connect e Tare.
2. **Nel player, solo nelle serie di lavoro:** forza attuale e picco della hold (aggiornamento ~10 volte al secondo), traccia degli ultimi 5 s.
3. **Registrazione:** solo serie di lavoro più ~1 s prima e dopo, segmentata per round, ripetizione e lato; curva in file privato, metriche in Room.
4. **Finished e diario:** per ogni hold curva, picco, tempo al picco dall’onset (soglia + 0,2 s di rilascio, come Frez/Crimpdeq), flag “incomplete”; `—` se l’onset è ambiguo.
5. **Export CSV** della sessione. Valori marcati “uncalibrated” finché non c’è una calibrazione con peso noto.

## Modalità per serie (decise con l’utente)

| Modalità | Timer | Misura |
|---|---|---|
| **Max pull** | Test a parte, il timer non conta | Picco, tempo al picco |
| **Intervals** (predefinita) | Parte dal segnale, come oggi | Curva dell’intervallo, picco, forza media |
| **Hold at load** | Parte quando la forza entra nella **fascia target** (carico ± 5%, modificabile) e ci resta ~0,3 s; il conteggio si data dall’ingresso in fascia | Curva, secondi dentro la fascia, forza media |

In **Hold at load** uscire dalla fascia **non termina la presa**: schermo rosso fuori, verde dentro, e un avviso (es. beep breve). Il conteggio prosegue; nel diario si registrano i secondi dentro e fuori fascia. Una tolleranza di ~0,3 s evita avvisi per piccoli scatti (rumore a riposo misurato ≈ ±0,1 kg). **Deciso:** si aspetta l’ingresso in fascia, poi si contano `x` secondi pieni (il workout si allunga dell’attesa). Attesa massima `y` (proposta 10 s, modificabile per serie): scaduta, il conteggio parte comunque e la presa è segnata “target not reached”.

## Funzioni successive, in ordine

1. RFD 20–80% e finestre 100/200 ms dalla curva salvata (con base ≥ 50 ms).
2. Picco per serie e lato nei grafici Progress e nei record (solo da registrazioni complete e calibrate).
3. Asimmetria L/R in % (i lati sono già noti dalle serie).
4. Fascia target in **Intervals** (in **Hold at load** è già nella versione minima), carico come % dell’ultimo Max pull.
5. Media e impulso per hold, utili nei repeaters.
6. Test max pull come workout predefinito; %BW con un peso corporeo datato.
7. Test critical force 24 × 7:3 come workout predefinito.
8. Hold avviata dalla trazione (come i dyno workout di Frez).

## Domande aperte

1. Registrazione **solo nelle hold** (consigliato) o per tutto il workout?
2. Soglia d’inizio trazione: **2 kg fissi** (come Frez/Crimpdeq) o una % del picco?
3. Il picco va in Progress/record già nella versione minima, o dopo la calibrazione?
4. Mostrare i kg prima della calibrazione, con l’etichetta “uncalibrated”?

## Passi, in ordine

| # | Deliverable | Prerequisiti | Verifica di accettazione |
|---|---|---|---|
| 1 | Mockup in inglese: card sensore, player con forza, Finished con curve per hold, diario, schermata Force | Risposte alle domande 1–2 | Approvazione esplicita; decisioni in `intervals/docs/DESIGN.md` |
| 2 | Modulo `:opencrimp` con decoder spostato da `:core`; `Recorder` con onset, fine tentativo, picco, tempo al picco, buchi, rollover | — | Test locali con i CSV reali: 175 e 1000 SPS danno gli stessi conteggi, Hz e picchi dell’analisi già fatta; pacchetti sintetici con rollover, buco e malformati gestiti |
| 3 | `ForceLink` (scan, connect, tare, start/stop, frequenza) + schermata Force con export CSV | Passi 1–2; Pixel 8a; sensore via USB | Sul Pixel: ≥ 970 campioni/s a 1000 SPS su 30 s, nessun buco > 2× l’intervallo tipico; il CSV esportato rianalizzato dà lo stesso esito |
| 4 | Calibrazione con due pesi noti (app Crimpdeq) e prova di ripetibilità | Hardware alimentato | Il secondo peso, non usato per calibrare, entro una tolleranza concordata |
| 5 | Tabella forza per round/ripetizione/lato + file curva; migrazione e regole di backup | Passo 2; domanda 1 | Robolectric: migrazione, restore di un backup v1 vecchio, curva mancante gestita; repeaters ×6 producono 6 righe distinte |
| 6 | Card sensore + forza live nel player; registrazione solo nelle hold | Passi 1, 3, 5 | Workout campione: timer identico con e senza sensore; disconnessione → timer prosegue, hold marcata incomplete; Discard elimina le curve |
| 7 | Finished e diario con curva, picco, tempo al picco per hold | Passo 6 | Metriche a schermo uguali a quelle del test del passo 2 sulla stessa curva; serie, round, ripetizione e lato corretti su un workout a due mani |
| 8 | Funzioni successive, una alla volta, nell’ordine sopra | Passo 7 (e 4 per record e %BW) | Ognuna con mockup approvato e test sulle curve salvate |

## Ricerca eseguita

| Modello effettivo | Input | Output | Cache read | Cache write |
|---|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | 67 641 | 6 262 | 557 562 | 0 |
| `anthropic/claude-opus-5-5:high` | 36 | 10 011 | 815 773 | 81 775 |

Verificati in prima persona: frase “not intended for training” sul sito Crimpdeq e funzioni di allenamento nel README v4.1.0; assenza dell’indice di ripetizione in `LoggedValue`; dati di affidabilità della critical force (CV 21% forza finale, 5,6% picco). Beastmaker, Crimpd, Climbalyzer e Kilter non verificati come app dinamometriche.
