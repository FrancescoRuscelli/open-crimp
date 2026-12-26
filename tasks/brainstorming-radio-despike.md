# Piano · eliminare via software i picchi radio

> **26/12/2026: filtro tolto** da sito e Intervals. I picchi venivano dal diodo 1N5817 (scavalcato: dal 2,2 % allo 0,1 %); senza, il filtro ritoccava solo rumore normale. Codice nella storia git (`cbae27f`). Resta il contatore «Radio spikes».

**Stato: solo piano. Nessun codice del progetto modificato** (prototipi di analisi solo in `/tmp`).

## Domanda e vincoli

“Qual è il modo migliore, senza degradare prestazioni e lettura, per eliminare le radio spikes via software?”

- Conservare sempre i campioni grezzi; non spostare né abbassare picco, tempo al picco, RFD; funzionare live (numero, grafico, Hold at load con beep, inizio trazione) e offline; stesso algoritmo in JS e Kotlin; 175 e 1000 SPS; costo e latenza minimi.
- Rivede la regola “nessun filtro sulle metriche” del [piano rumore](brainstorming-noise-module.md): ora c’è un disturbo misurato che falsa le metriche.

## Evidenza

**Registrazioni del 23/12 (USB, 980,5 campioni/s, nessun buco):** picchi **solo positivi**, +0,17…+0,64 kg su σ 0,028 kg, nel **2,1–2,35 %** dei campioni (ultima **5,3 %**), raffiche di 1–3 campioni (ultima soprattutto 2–3), intervalli multipli di ~15 ms (30, 60, 90 ms). **Identici con l’app Crimpdeq e con Open-Crimp**: il problema è hardware/ambiente, non la pagina. Il 21–22/12 erano 0–0,02 %: qualcosa è cambiato (cablaggio, disposizione, ambiente — da chiarire).

**Fonti verificate:**
- [Crimpdeq firmware v4.1.0, `main.rs`](https://github.com/crimpdeq/crimpdeq-firmware/blob/v4.1.0/src/main.rs): potenza radio fissa **+9 dBm** (`TxPower::P9`); il commento riporta che su PCB V3 +20 dBm dava picchi a un solo campione fino a 1,4 kg, +9 dBm fino a 0,12 kg, **0 dBm entro il rumore dell’ADC**. Intervallo di connessione 15 ms, fino a 30 campioni per notifica.
- [crimpdeq-firmware#86](https://github.com/crimpdeq/crimpdeq-firmware/issues/86): sulla scheda colpita **la mediana 3/5/7 lascia 15,8 % di outlier a 1000 SPS** (troppe conversioni sporche per evento); con ingressi in corto (MUX 1110) niente picchi → il disturbo entra da **AIN0/AIN1**; 251 B + PHY 2M non risolvono; la PCB v4 con **22 pF C0G su AIN0/AIN1** e filtro dell’eccitazione non ha picchi a +9 dBm.
- [TI ADS1220](https://www.ti.com/lit/ds/symlink/ads1220.pdf) §9.1.2/§9.2.1.2: per EMI/RFI un filtro RC esterno sugli ingressi (esempio 1 kΩ per ingresso, 100 nF differenziale, 10 nF di modo comune). L’RFI rettificata dà errori a **un solo segno**, che un passa-basso non toglie (ADI AN-671, citata da una ricerca, PDF non letto).
- Letteratura: [Hampel generalizzati, Pearson 2016](https://doi.org/10.1186/s13634-016-0383-6); [Goring & Nikora 2002](https://doi.org/10.1061/(ASCE)0733-9429(2002)128:1(117)); morfologia per ECG ([Sun 2002](https://doi.org/10.1016/s0010-4825(02)00034-3)).

## Prototipo eseguito (script in /tmp, non nel progetto)

*White top-hat* a un solo lato: residuo = campione − apertura morfologica (minimo poi massimo su W = 6 ms + 1 campione: **7 a 1000 SPS, 3 a 175**); “nucleo” se il residuo supera **0,2 kg**, esteso ai campioni vicini con residuo > 2σ; i campioni marcati sono sostituiti dall’interpolazione lineare nel tempo fra i vicini buoni.

| Prova | Risultato |
|---|---|
| Fixture pulita 1000 SPS | 1 campione sostituito (residuo 0,23 kg, probabilmente un piccolo picco radio vero); **metriche di tutte le 13 trazioni identiche** |
| Fixture pulita 175 SPS | 0 sostituiti; metriche identiche |
| Stesso metodo con nucleo a max(5σ, 0,12 kg) | **Troppo aggressivo**: 27 sostituiti a 1000 e 5 a 175; picco −0,15 kg a 175, tempo al picco spostato di 156 ms |
| 4 CSV con picchi (Crimpdeq e Open-Crimp) | **2,2–5,3 % → 0,15–0,23 %** di campioni anomali residui |
| Picchi reali iniettati ogni 30–60 ms sulle trazioni pulite a 1000 SPS | errore max: picco **0,62 → 0,003 kg**, RFD 0–100 **25,6 → 4,8 kg/s**, RFD 0–200 **15,5 → 1,9**, picco RFD **11,0 → 3,6**, impulso **1,77 → 0,01 kg·s**, tempo al picco **1348 → 40 ms** |
| Intervalli tra campioni > 1,15 ms come segnale di evento radio | l’80 % delle raffiche inizia vicino a uno di essi, ma ci sono anche **nelle registrazioni pulite**: abbassare la soglia lì produce falsi (12–660 sostituzioni sulla fixture pulita). Utile solo come diagnostica |

Residuo massimo del rumore vero con W = 7: 0,163 kg (p99,99) sulla fixture pulita; i picchi radio stanno quasi tutti sopra 0,2 kg.

## Confronto delle due ricerche

**Concordano:** rilevamento **a un solo lato** di tratti brevi (≤ 4 campioni a 1000 SPS) e sostituzione per **interpolazione lineare** solo dei campioni marcati; grezzo sempre conservato ed esportato; scartare mediana continua, passa-basso, Goring–Nikora/wavelet e maschere periodiche cieche; la vera cura è alla fonte (RC/22 pF su AIN0/AIN1, ferriti, fili intrecciati e lontani dall’antenna, oppure potenza TX più bassa).

**Differenze:** Sol propone residui rispetto alla retta fra due ancore con controlli di salita/rientro; Opus il top-hat morfologico. Sono la stessa idea; il top-hat è più semplice (nessun caso speciale per rampe: conserva esattamente salite e discese più larghe di W) ed è quello che il prototipo ha validato. La soglia del nucleo proposta da Opus (max(5σ, 0,12 kg)) **è risultata troppo bassa** sui dati: si adotta **0,2 kg**. L’ipotesi di Opus sugli intervalli lunghi come marcatore radio è vera ma non discriminante (vedi tabella).

## Raccomandazione

1. **Alla fonte, appena possibile:** chiarire cosa è cambiato il 23/12; intrecciare e allontanare i fili della cella dall’antenna; filtro RC del [blueprint](../case/filtro-blueprint.png) con **22 pF C0G** su AIN0/AIN1 e ferriti (come PCB v4). In alternativa, fork del firmware con TX a 0 dBm (meno portata).
2. **Software subito, come rete di sicurezza:** modulo separato `despike` (JS e Kotlin), top-hat W = 6 ms + 1, nucleo 0,2 kg, code > 2σ, interpolazione nel tempo. Produce una **curva pulita derivata** usata da numero live, grafico, inizio trazione, fascia Hold at load, metriche; il **grezzo resta** salvato, esportato e visibile a richiesta. Latenza live: W − 1 campioni (6 ms a 1000 SPS, ~12 ms a 175).
3. **Trasparenza:** campioni sostituiti mostrati in grigio; la salute dei dati riporta “Radio spikes · repaired x % · residual y %”; una trazione con il picco dentro una sostituzione è segnata.
4. **Non usare:** mediana 3/5/7 (insufficiente, tocca ogni campione), passa-basso, filtri iterativi a due lati, soglie abbassate vicino agli intervalli lunghi.

## Domande aperte

1. Cosa è cambiato tra il 22 e il 23/12 (fili, scatola, posizione, alimentazione, PC)?
2. Accetti un **fork del firmware** con potenza radio più bassa, o restiamo sullo stock?
3. **Tempo al picco su un plateau** è instabile anche con 3 g di differenza (40 ms di errore residuo, 156 ms nel caso aggressivo): aggiungere un “tempo al 95 % del picco”, più robusto, accanto a quello attuale?
4. La vista principale deve mostrare la curva pulita (proposta) o il grezzo?

## Passi, in ordine

| # | Deliverable | Prerequisiti | Verifica di accettazione |
|---|---|---|---|
| 1 | Mockup: grafico con campioni sostituiti in grigio, interruttore raw/clean, salute “repaired/residual”, trazioni segnate | Domande 3–4 | Approvazione esplicita |
| 2 | `despike.js` con test: fixture pulite, 4 CSV con picchi come fixture, iniezione con seme fisso | Passo 1 | Fixture pulite: ≤ 1 sostituzione e metriche identiche; CSV reali: residuo ≤ 0,3 %; iniezione: picco ≤ 0,02 kg, RFD 0–200 ≤ 2 kg/s, impulso ≤ 0,5 %, nessuna trazione persa o in più; RFD 0–100 e tempo al picco riportati e confrontati con il passo 6 |
| 3 | Uso live e offline nella web app (ritardo W − 1, curva pulita per tutte le viste, grezzo esportato) | Passo 2 | Replay con il sensore finto di un CSV con picchi: pallino non più rosso per i picchi, residuo mostrato, nessun errore; export identico al grezzo |
| 4 | Porting in Kotlin (`:opencrimp`) con lo stesso file di valori attesi | Passi 2–3 | Stessi risultati in `noise.test.mjs` e `ForceTest.kt` |
| 5 | Prova alla fonte: fili, poi filtro RC/22 pF; se accettato, fork TX 0 dBm | Domande 1–2 | 30 s a riposo a 1000 SPS con < 0,1 % di campioni anomali **prima** del despike |
| 6 | Se approvato: “tempo al 95 % del picco” | Domanda 3 | Con i picchi iniettati varia < 10 ms |

## Ricerca eseguita

| Modello effettivo | Input | Output | Cache read | Cache write |
|---|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | 70 373 | 8 702 | 403 075 | 0 |
| `anthropic/claude-opus-5-5:high` | 24 | 25 784 | 451 686 | 85 941 |

Verificati in prima persona: commento sulla potenza TX e `TxPower::P9` nel firmware v4.1.0; tabelle di #86 (mediana insufficiente a 1000/600 SPS, ingressi in corto, 0 dBm, PCB v4); tutti i numeri del prototipo sulle fixture e sui 4 CSV.
