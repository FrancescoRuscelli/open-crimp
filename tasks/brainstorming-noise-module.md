# Piano · modulo per il rumore del segnale di forza

**Stato: solo piano. Nessun codice modificato.**

## Domanda e vincoli

“Dobbiamo fare un piccolo modulo per gestire il rumore.” Approccio minimo e corretto per Open-Crimp (ESP32-C3 + ADS1220, Crimpdeq v4.1.0 stock, piastra BX).

- Conservare **sempre i campioni grezzi**. Picco, tempo al picco e picchi esplosivi non devono essere spostati né abbassati da filtri.
- Uso live (numero, grafico, fascia Hold at load con beep, inizio trazione) e offline (metriche dopo la trazione).
- Stesse definizioni in `open-crimp/web/force.js` e `intervals/opencrimp/.../Force.kt`, testate sulle stesse fixture. Niente dipendenze.
- Problemi osservati: trazioni “fantasma” appena sopra 2 kg con tempo al picco di 1–10 ms; RFD sensibile al rumore a 1000 SPS; possibili picchi spuri dal Bluetooth.

## Fatti verificati

- **Il firmware non filtra lo stream**: una conversione per campione; medie solo per tara (200 ms) e calibrazione ([ads1220.rs](https://github.com/crimpdeq/crimpdeq-firmware/blob/v4.1.0/src/ads1220.rs), [main.rs](https://github.com/crimpdeq/crimpdeq-firmware/blob/v4.1.0/src/main.rs)). Guadagno 128, normal mode, riferimento esterno.
- **ADS1220** ([datasheet TI](https://www.ti.com/lit/ds/symlink/ads1220.pdf), §8.3.6 e tabelle 7-1/8-4): filtro digitale *single-cycle settling*, nessuna latenza di più campioni; banda −3 dB **77,8 Hz a 175 SPS** e **483,8 Hz a 1000 SPS**; il rumore cresce con la frequenza (0,26 → 0,70 µVrms a guadagno 128). Il notch 50/60 Hz esiste solo a 20 SPS.
- **Le nostre fixture a riposo** (1 s iniziale e finale, alimentazione USB), con mediana e σ robusto = 1,4826·MAD:

  | Frequenza | σ robusto | Min … max | Campioni > mediana + 6σ |
  |---|---:|---:|---:|
  | 175 SPS | 0,016–0,022 kg | −0,064 … +0,034 | 0 |
  | 1000 SPS | 0,028–0,031 kg | −0,106 … +0,091 | 0 |

  Il rumore è ~70 volte sotto la soglia di 2 kg; **nessun picco Bluetooth** in queste registrazioni.
- **Picchi Bluetooth reali esistono su altre schede**: su una PCB Crimpdeq V3 picchi solo positivi fino a 0,9 kg ogni 15 ms, nel 16% dei campioni a 1000 SPS; il filtro mediano in firmware non bastava; la soluzione è stata hardware (condensatori + ferriti) ([firmware#86](https://github.com/crimpdeq/crimpdeq-firmware/issues/86), [pcb#38](https://github.com/crimpdeq/crimpdeq-pcb/issues/38)).
- **Trazioni fantasma nelle fixture**: tutte le trazioni durano ≥ 151 ms (anche i colpi rapidi da ~5,5 kg con 52 ms al picco), tranne due che durano **4 ms e 20 ms** con picco 2,06 e 2,14 kg. Un limite di ampiezza (es. picco < 3 kg) scarterebbe invece una trazione lenta vera da 2,77 kg tenuta 1,07 s.
- **Letteratura RFD** ([Maffiuletti et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4875063/)): campionare ≥ 1 kHz, filtraggio minimo, onset con soglia bassa (es. base + 3 SD), scartare le prove con pretensione. Filtri passa-basso bassi (10 Hz) distorcono onset e forze a tempo fisso; a 100 Hz l’effetto è trascurabile ([Dos’Santos 2018](https://doi.org/10.1519/JSC.0000000000002473), solo abstract letto; [Moir 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6458573/)). Studi su trazione isometrica, non sulle dita.
- **Crimpdeq App** calcola picco e RFD sul grezzo, pendenza su almeno 50 ms ([force_stats.dart](https://github.com/crimpdeq/crimpdeq-app/blob/v4.1.0/lib/analysis/force_stats.dart)).
- **Parità JS/Kotlin oggi incompleta**: `pullMetrics` (RFD, impulso, forze a 100/200 ms) esiste solo in `force.js`, non ancora in `Force.kt`.

## Confronto delle due ricerche

**Concordano:** non filtrare i dati né le metriche; stimare base e rumore in modo robusto; onset a 3σ come dato **aggiuntivo**, non al posto dei 2 kg; niente mediana/Hampel di default (possono tagliare transitori veri e non bastano contro le raffiche); i picchi Bluetooth si curano alla fonte (hardware); smussare solo ciò che si mostra; 175–330 SPS per le prese lunghe, 1000 per l’esplosività.

**Divergono, e cosa dicono i dati:**

| Punto | Sol | Opus | Scelta |
|---|---|---|---|
| Conferma trazione | 20 ms consecutivi sopra 2 kg | 100 ms sopra soglia **e** picco ≥ soglia + 1 kg | **Solo durata: ≥ 50 ms** (modificabile). Le fixture hanno un vuoto netto tra 20 ms (fantasma) e 151 ms (vere); 20 ms lascerebbe passare il fantasma da 20 ms; il limite di ampiezza scarterebbe una trazione vera da 2,77 kg. |
| Numero live | EMA τ = 30 ms | mediana degli ultimi 50 ms | **Mediana 50 ms**: robusta anche a eventuali picchi Bluetooth, nessun bias. Solo per il numero. |
| Incertezza RFD | — | rumore RFD = √2·σ / 0,05 s; picco RFD “incerto” se < 5× | Adottata: costa una riga e spiega quando l’RFD non è affidabile. |
| Butterworth offline | 100–150 Hz, solo se RFD instabile | ≥ 50 Hz, solo in un test | **Non ora**: la pendenza su 50 ms è già un passa-basso; da riconsiderare solo con dati che lo richiedono. |

## Raccomandazione

Un piccolo modulo `noise` (JS + Kotlin speculari), senza filtri sul segnale:

1. **Base robusta** prima di ogni trazione: mediana e σ = 1,4826·MAD sui 300 ms già conservati (`PRE_US`); riusata per lo stato “a riposo” del pannello Link & data.
2. **Onset** all’indietro dal campione a 2 kg: ultimo campione ≤ base + max(3σ, 0,05 kg) → `onsetUs`. `startUs` a 2 kg resta invariato.
3. **Validità**: trazione valida solo se dura **≥ 50 ms**; live si conferma dopo 50 ms e si retrodata all’inizio (come la fascia). **Pretensione** segnalata se nei 200 ms prima dell’onset il range supera max(6σ, 0,1 kg).
4. **Diagnostica Bluetooth a riposo**: quota di campioni > mediana + 6σ; sopra 0,5% avviso “possibili picchi radio: filtro RC/ferriti”.
5. **Solo display**: numero live = mediana degli ultimi 50 ms; grafico invariato (min/max per pixel).
6. **RFD**: valori grezzi; aggiunta dell’incertezza e del flag “uncertain”.
7. **Frequenza**: suggerimento nell’interfaccia — 175/330 SPS per le prese, 1000 per i test esplosivi.

Il filtro RC del [blueprint](../case/filtro-blueprint.png) va montato solo se la diagnostica trova picchi; secondo una delle ricerche (inferenza) il blueprint non ha le ferriti della V4 Crimpdeq, quindi da solo potrebbe non bastare.

## Domande aperte

1. **Tempo al picco e RFD 0–100/200 ms**: dall’inizio a 2 kg (come Frez/Crimpdeq, confrontabile con le app) o dall’onset a 3σ (come la letteratura)? Proposta: mostrare entrambi, 2 kg come principale.
2. **Trazione legittima più breve**: un “contact strength tap” può durare meno di 50 ms? Se sì, il limite va abbassato.
3. Serve una registrazione **a riposo di 30 s a batteria** (quando arriva il diodo) per controllare i picchi radio senza USB.

## Passi, in ordine

| # | Deliverable | Prerequisiti | Verifica di accettazione |
|---|---|---|---|
| 1 | Mockup: onset e fantasmi scartati nel dettaglio/tabella, flag “uncertain”, avviso radio, suggerimento SPS | Domanda 1 | Approvazione esplicita |
| 2 | `baseline()` e `onset()` in `force.js` con test | Passo 1 | Fixture a riposo: σ 0,016–0,022 (175) e 0,028–0,031 (1000); `onsetUs ≤ startUs` e entro 300 ms per ogni trazione; rampa sintetica con rumore deterministico: onset a ±2 ms dal vero |
| 3 | Validità ≥ 50 ms (live e offline) + pretensione | Passo 2 | Fixture 1000 SPS: 13 trazioni valide, scartate solo quelle da 4 e 20 ms; 175 SPS: tutte e 9 valide; picchi e tempi al picco delle trazioni valide invariati |
| 4 | Diagnostica radio, incertezza RFD, numero live a mediana 50 ms nella web app | Passi 2–3 | Fixture: 0 campioni oltre 6σ, nessun avviso; test sintetico con picchi +0,9 kg ogni 15 ms: avviso acceso, picco e RFD grezzi invariati |
| 5 | Porting in `Force.kt`: `pullMetrics` (mancante) + modulo `noise`; file di valori attesi comune | Passi 2–4 | Stessi valori in `force.test.mjs` e `ForceTest.kt` da un unico file di riferimento generato dalle fixture |
| 6 | Registrazione a riposo di 30 s a batteria | Diodo Schottky montato | Diagnostica radio sotto 0,5%, oppure decisione documentata sul filtro RC |

## Ricerca eseguita

| Modello effettivo | Input | Output | Cache read | Cache write |
|---|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | 82 100 | 6 934 | 830 166 | 0 |
| `anthropic/claude-opus-5-5:high` | 34 | 17 859 | 789 434 | 87 765 |

Verificati in prima persona: banda −3 dB e *single-cycle settling* nel datasheet TI; testo di firmware#86 (picchi fino a 0,909 kg, 16% di outlier a 1000 SPS, chiuso); σ robusto, estremi e outlier delle fixture; durate di tutte le trazioni nelle fixture.
