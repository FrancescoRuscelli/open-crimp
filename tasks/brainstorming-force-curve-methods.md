# Piano · metodi per elaborare la curva forza–tempo

**Stato: solo piano. Nessun codice modificato.** Estende [il piano del modulo rumore](brainstorming-noise-module.md) e il [mockup della salute dei dati](../web/mockups/health.html).

## Domanda e vincoli

“Ci sono vari modi per gestire una curva di segnali: capiamo quali sono i migliori, anche da paper e metodi state of the art.”

- Campioni grezzi f32 kg + u32 µs da Crimpdeq v4.1.0, 175–1000 SPS (≈171,7 e ≈980 effettivi). Rumore a riposo σ robusto ≈0,016–0,022 kg (175) e ≈0,028–0,031 kg (1000); nessun picco radio nelle registrazioni USB.
- Uso: prese a tempo, repeaters, Hold at load in Intervals; web app per PC. Metriche: picco, tempo al picco, RFD, media, impulso, tempo in fascia, fatica tra ripetizioni, asimmetria L/R; poi critical force e test max.
- Conservare sempre il grezzo; JS (`force.js`) e Kotlin (`Force.kt`) con le stesse definizioni e le stesse fixture.

## Cosa dice la letteratura (fonti primarie)

- **Filtrare il meno possibile.** [Maffiuletti et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4875063/): campionare ≥ 1 kHz, filtraggio minimo; se serve, Butterworth 4° ordine a fase zero “al cutoff più alto possibile”. Su trazione isometrica a 1000 Hz, un passa-basso a 10 Hz sottostima le forze a 50–200 ms; a 100 Hz le differenze sono ≤ 0,8 % e sul picco ≤ 0,7 %; gli autori consigliano i dati non filtrati ([Dos’Santos 2018](https://doi.org/10.1519/JSC.0000000000002473), [Moir 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6458573/)). A 175 SPS un taglio a 100 Hz è impossibile (Nyquist ≈ 86 Hz).
- **Onset.** Gold standard = individuazione visiva; alternativa automatica = soglia bassa, es. base + 3 SD; scartare prove con pretensione o contromovimento (base che varia nei 200 ms prima). Raccogliere ≥ 5 prove buone e mediare le 3 migliori (Maffiuletti 2016). Soglie diverse non sono equivalenti al visivo ([Chichester eprint 5970](https://eprints.chi.ac.uk/id/eprint/5970/)). Hodges–Bui e Bonato sono metodi per EMG, non per forza.
- **RFD.** Forza a t e RFD 0–t sono **numericamente equivalenti**: non mostrarle entrambe. Il picco RFD a finestra mobile cade “in un punto incoerente” della curva: meno standard delle finestre fisse; CV 0–50 ms 12,8–16,6 %, 0–100 ms ≈ 5 %, forza massima 2–4 % (Maffiuletti 2016).
- **RFD sulle dita** è poco ripetibile: CV 17–31 % in intermedi/avanzati, ≤ 10 % solo negli élite con RFD 0–picco o 0–250 ms ([Stien 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7997018/)); ICC tra sessioni 0,88/0,91 per RFD 100/200 ms ([Michailov–Baláš](https://zenodo.org/records/14729931)). Revisione 2025: forza massima ICC 0,85–0,99, RFD più bassi; nessun MDC pubblicato ([PMC12521219](https://pmc.ncbi.nlm.nih.gov/articles/PMC12521219/)).
- **Critical force.** All-out 24 × 7:3 s; per ripetizione picco, media, impulso; **CF = media delle ultime 6**, W′ = impulso sopra la CF ([Giles/Fryer 2021](https://eprints.glos.ac.uk/8771/)). Ripetibilità: CF CV 21 %, W′ 13 %, picco 5,6 % ([McClean 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449326/)). ClimbrLab/Tindeq usa le ultime 3: definizioni non confrontabili tra app.
- **Confronti.** Errore tipico = SD delle differenze/√2, MDC95 da prove ripetute dell’utente ([Hopkins](https://sportscience.sportsci.org/resource/stats/Hopkins_SportsMed_rely_00.pdf)); CV tra giorni del Tindeq sul picco 6,2 % ([Labott](https://pmc.ncbi.nlm.nih.gov/articles/PMC9353027/)).
- **Display live.** Il [1€ filter](https://gery.casiez.net/publications/CHI2012-casiez.pdf) è un passa-basso adattivo a 2 parametri, pensato per ridurre il tremolio senza ritardo percepibile.
- **App, verificato sulle pagine ufficiali.** Frez usa soglie diverse per funzione: [Live Data](https://www.frez.app/en/features/live-data) 2 kg, [Dyno workouts](https://www.frez.app/en/features/dyno-workouts) 3 kg, [Peak force](https://www.frez.app/en/features/peak-force) 1 kg, [RFD](https://www.frez.app/en/features/rfd) inizio a salto di 2/5/10 N tra due letture; asimmetria “rispetto al lato più debole” (26,0 vs 31,2 kg → destra 20 % più forte). [Crimpdeq App](https://github.com/crimpdeq/crimpdeq-app/blob/v4.1.0/lib/analysis/force_stats.dart): picco grezzo, pendenza ≥ 50 ms. Nessuna app documenta filtri.

## Confronto delle due ricerche

**Concordano:** nessun filtro sulle metriche; display smussato a parte; onset 3σ separato dai 2 kg, con pretensione; finestre RFD fisse come metriche principali, picco RFD secondario; rinviare CUSUM/PELT/Bayes, Kalman, Savitzky-Golay, wavelet, Whittaker-Eilers (nessun vantaggio provato su segnali di forza puliti, più parametri); Butterworth solo come confronto offline; fatica per ripetizione; MDC personale.

**Divergenze risolte:**
- *Soglie Frez*: Opus diceva 3 kg, Sol 1 kg. Entrambe vere, per funzioni diverse (verificato sopra). Il commento “as Frez” in `force.js` vale per Live Data; da precisare.
- *Asimmetria*: Sol `(R−L)/max`, Opus `(max−min)/max` (Bishop). Scelta: **`(forte − debole)/debole`**, come Frez, perché l’utente usa Frez e così i numeri si confrontano; con segno del lato più forte.
- *CF ultime 6 o 3*: si segue Giles/Frez (ultime 6) e si dichiara la definizione.
- Solo Sol nota che oggi media, impulso e tempo in fascia **attraversano i buchi** e che il tempo in fascia attribuisce ogni Δt allo stato del campione a destra. Da correggere: finestre con buchi marcate incomplete.

## Raccomandazione per fase

| Fase | Adottare ora | Dopo | Evitare |
|---|---|---|---|
| Acquisizione | Clock del sensore per le metriche, arrivo BLE per la freschezza; buchi marcati; interpolazione solo tra campioni integri | Ricampionare solo per confronti offline, con anti-alias | Interpolare o integrare attraverso i buchi |
| Rumore | Nessun filtro sulle metriche; numero live = mediana 50 ms | 1€ filter se il numero risulta a scatti | SG, wavelet, Whittaker, Kalman |
| Onset/offset | 2 kg (compatibile) + onset 3σ retrodatato; durata ≥ 50 ms; pretensione; rilascio 0,2 s | Isteresi start/stop separata (come Frez); annotazioni visive come riferimento | CUSUM/PELT/Bayes; salto tra due letture (dipende dalla frequenza) |
| Metriche | Picco grezzo; **RFD 0–100 e 0–200 ms dall’onset** come principali (togliere F@100/F@200 duplicate, o solo nel dettaglio); RFD 20–80 %; picco RFD secondario marcato incerto; RFD/picco; impulso trapezoidale senza buchi | Best-of-N nei test max (media delle 3 migliori su ≥ 5) | Derivata punto-punto; “RFD index” senza formula |
| Ripetizioni/fascia | Ripetizioni dal timer, confermate ≥ 50 ms; tempo in fascia ai crossing interpolati | Media in finestra centrale (escludendo i primi/ultimi 0,5 s), da validare | Picco smussato come “plateau” |
| Fatica | Per ripetizione: picco, media, impulso, completamento; calo tra ripetizioni comparabili | CF = media ultime 6, W′ sopra la CF, con avviso CV 21 % | Modello a 2 parametri senza più sessioni |
| Confronti | %BW con peso datato; asimmetria come Frez | Errore tipico e MDC95 personali da prove ripetute | Confronti tra app con definizioni diverse |
| Frequenza | 175 SPS prese/repeaters; 1000 per esplosività e RFD | — | RFD affidabile a 175 SPS senza avviso |

## Domande aperte

1. **Deciso:** RFD dall’onset (primo movimento); tempo al picco mostrato da entrambi, 2 kg principale per confronto con le app.
4. **Frequenza per tipo di presa (proposta):** in Intervals una frequenza per workout, scelta in automatico — 1000 SPS se c’è almeno una serie esplosiva/Max pull, altrimenti 175 SPS; modificabile. Il firmware cambia frequenza solo a misura ferma (la Crimpdeq App lo blocca durante la misura; firmware vecchi si riavviavano, crimpdeq-firmware#83). Nella web app: frequenza suggerita dalla modalità, sempre modificabile.
5. **Asimmetria (proposta):** stessa serie e stessa presa nella sessione; valore di ogni lato = picco migliore (repeaters: media dei picchi delle ripetizioni); asimmetria = (forte − debole) / debole × 100, con il lato più forte (come Frez). Differenze sotto l’errore di misura (CV del picco ≈ 5–6 % in letteratura, poi MDC personale) mostrate come “within error”.
2. ~~Togliere dalla tabella Force @100/@200 ms~~ **Deciso:** via dalla tabella, restano solo nel dettaglio della trazione.
3. Test max e critical force: quando? Servono registrazioni reali 7:3 per le fixture.

## Passi, in ordine

| # | Deliverable | Prerequisiti | Verifica di accettazione |
|---|---|---|---|
| 1 | Mockup: RFD dall’onset, tabella senza duplicati, flag “uncertain”/“incomplete”, asimmetria | Domande 1–2 | Approvazione esplicita |
| 2 | Modulo rumore (piano esistente: base robusta, onset 3σ, ≥ 50 ms, pretensione, radio, salute dati) | Mockup salute approvato | Criteri del [piano rumore](brainstorming-noise-module.md) |
| 3 | Buchi: media, impulso e tempo in fascia non attraversano i gap; metriche marcate incomplete; crossing della fascia interpolati | Passo 2 | Test con un campione tolto e un buco di 50 ms iniettati nella fixture 1000 SPS: metriche fuori dal buco invariate, quelle che lo attraversano marcate; rampa sintetica attraverso la fascia: tempo in fascia esatto a ±1 intervallo |
| 4 | RFD dall’onset, RFD/picco, picco RFD secondario con incertezza √2·σ/0,05 s | Passi 2–3 | Rampa sintetica 20 kg/s con rumore deterministico σ reale: RFD 0–100 a ±1 kg/s; fixture: picchi e tempi da 2 kg invariati |
| 5 | Confronto offline Butterworth 100 Hz solo nei test (fixture 1000 SPS) | Passo 4 | Differenza < 1 % su picco e RFD 0–100/0–200; se maggiore, decisione documentata |
| 6 | Decimazione della fixture 1000 → ~175 SPS nei test | Passo 4 | Bias misurato su tempo al picco, RFD 0–100 e picco RFD; usato per l’avviso “RFD approximate at 175 SPS” |
| 7 | Porting in `Force.kt` (oggi manca `pullMetrics`) con file di valori attesi comune | Passi 3–4 | Stessi valori in `force.test.mjs` e `ForceTest.kt` |
| 8 | Dopo: fatica per ripetizione, CF/W′, best-of-N, MDC personale | Registrazioni reali 7:3 e retest | Fixture 7:3: CF ultime 6 calcolata; mockup approvato |

## Ricerca eseguita

| Modello effettivo | Input | Output | Cache read | Cache write |
|---|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | 71 300 | 7 110 | 546 869 | 0 |
| `anthropic/claude-opus-5-5:high` | 26 | 11 127 | 415 822 | 63 821 |

Verificati in prima persona: soglie e formula di asimmetria di Frez sulle quattro pagine ufficiali. Le altre citazioni sono riportate dalle due ricerche, con fonti primarie; alcuni testi completi (Levernier & Laffaye 2019, Giles 2019, Hodges & Bui) non erano accessibili.
