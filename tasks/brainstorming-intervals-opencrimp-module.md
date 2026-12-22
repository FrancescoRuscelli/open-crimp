# Piano · modulo Open-Crimp dentro il repo Intervals

**Stato: solo piano. Nessun codice modificato in questa fase.**

## Domanda e vincoli

“Sviluppiamo per ora un modulo separato in Intervals come app.” **Deciso con l’utente:** niente app Android autonoma. Un modulo Open-Crimp nel repo `~/intervals`, incluso solo da Intervals: forza live nel player, curva nel diario, una semplice schermata **Force** per i test veloci. L’uso senza Intervals lo coprirà la PWA futura.

- Intervals (`f6c808e` + file non committati): Kotlin/Compose, moduli `:core` (JVM) e `:app` (`app.intervals`, minSdk 26, target 37, Room 2.8.5, Robolectric). Regole del repo: **mockup approvati prima di programmare schermate**; nessuna attribuzione AI nei commit.
- Non committati in Intervals: `core/.../Crimpdeq.kt` + `CrimpdeqTest.kt` (decoder pacchetti `0x01`), `docs/mockups/intervals-open-crimp.html` (non approvato).
- Sensore: Crimpdeq v4.1.0 stock, `Progressor_7125`, servizio `7e4e1701…`, notify `…1702`, write `…1703`. Prove su PC Linux: 171,7 campioni/s a 175 SPS e 980 a 1000 SPS, senza buchi nei timestamp. **Nessuna prova sul Pixel.** Batteria non affidabile (diodo): sviluppo con sensore alimentato via USB.

## Fonti verificate

- Repo Intervals: `settings.gradle.kts` (`include(":core", ":app")`), `build.gradle.kts` radice (solo `com.android.application` 9.5.1, nessun plugin library), `AndroidManifest.xml` (nessun permesso BLE; `PlayerService` `mediaPlayback`), `Journal.kt` (`Session`/`LoggedValue` scalari), `Backup.kt` (v1, chiavi sconosciute ignorate, restore sostitutivo).
- [Crimpdeq firmware v4.1.0](https://github.com/crimpdeq/crimpdeq-firmware/tree/v4.1.0/src): `ble.rs` `CONNECTIONS_MAX = 1` → **una sola app collegata alla volta**; `progressor.rs` fino a **30 campioni per notifica**.
- [Librerie Android](https://developer.android.com/studio/projects/android-library) e [unione dei manifest](https://developer.android.com/build/manage-manifests): i permessi dichiarati dalla libreria entrano automaticamente in Intervals.
- [Permessi Bluetooth](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions): Android 12+ `BLUETOOTH_SCAN` (con `neverForLocation`) e `BLUETOOTH_CONNECT` a runtime; fino ad API 30 permessi legacy e posizione per la scansione.
- [Tipi di foreground service](https://developer.android.com/develop/background-work/services/fgs/service-types) e [dichiarazione](https://developer.android.com/develop/background-work/services/fgs/declare): `connectedDevice` richiede `FOREGROUND_SERVICE_CONNECTED_DEVICE` e un permesso Bluetooth concesso; **più tipi si combinano con `|`** sullo stesso servizio (verificato).
- [Feature Delivery](https://developer.android.com/guide/playcore/feature-delivery/on-demand): un dynamic feature è parte dell’app base, non un’app autonoma.
- [Auto Backup](https://developer.android.com/identity/data/autobackup): oltre 25 MB non salva nulla nel cloud; [SQLite best practices](https://developer.android.com/topic/performance/sqlite-performance-best-practices): dati grandi in file, percorso nel DB.
- [Web Bluetooth, stato](https://github.com/WebBluetoothCG/web-bluetooth/blob/main/implementation-status.md) e dati MDN: Chrome Android sì, **Android WebView no**. Per la PWA si condividono specifica e fixture, non il codice Android.
- [AGP 9 e Kotlin Multiplatform](https://blog.jetbrains.com/kotlin/2026/01/update-your-projects-for-agp9/) (riportato da una ricerca): KMP richiede un plugin Android dedicato. Motivo in più per **non** fare KMP ora.

## Confronto delle due ricerche

**Concordano:** due APK sopra la stessa libreria (poi scartato con l'utente); niente dynamic feature, niente IPC tra app; un solo proprietario della connessione GATT per processo; curva completa in **file privato** + metadati, picco e TTP in **Room**; timer indipendente dal sensore, perdita BLE = registrazione incompleta; test JVM con i CSV reali, GATT e permessi solo sul Pixel; mockup prima delle schermate; PWA solo con specifica e fixture condivise.

**Divergono:**
| Punto | Sol | Opus | Scelta |
|---|---|---|---|
| Moduli | `:opencrimp-core` JVM, `:opencrimp-ble` lib, `:opencrimp-app` | `:force` JVM, `:sensor` lib, `:crimp` app | **Un modulo**: libreria `:opencrimp`. Entrambe le ricerche proponevano anche un APK autonomo; scartato perché la PWA copre l’uso senza Intervals. I test del codice puro stanno in `src/test` della libreria, eseguiti come [test locale JVM](https://developer.android.com/training/testing/local-tests) senza Robolectric. Un modulo JVM in più serve solo se arriva KMP/web. |
| Grafico Compose | Fuori dalla libreria BLE | Nella libreria | In `:app`, insieme alle altre schermate: con una sola app non c’è niente da condividere. |
| Servizio | Uno `connectedDevice` | Due FGS paralleli, unibili dopo | Pilota: servizio della libreria. Nel player valutare di aggiungere `connectedDevice` a `PlayerService` (tipi combinabili, verificato) per evitare due notifiche. |
| Backup | Gestire file assenti dopo restore | Escludere le curve dall’Auto Backup | Entrambe: escludere la cartella delle curve, tollerare curve mancanti. |

## Raccomandazione

```text
:core        (esistente, workout/diario)  — non conosce il sensore
:opencrimp   (com.android.library)        — protocollo, Recorder, metriche, ForceLink GATT, permessi
:app         (Intervals)                  — dipende da :opencrimp; schermata Force, player, diario
```

Spostare `Crimpdeq.kt` e il suo test da `:core` a `:opencrimp`. `ForceLink` è un singleton di processo come `IntervalsApp.player`: unico proprietario della `BluetoothGatt`. Il firmware accetta una sola connessione: se la PWA o Crimpdeq App sono collegate, Intervals non si connette. Tempo: timestamp del sensore per campioni e rollover; un ancoraggio a `elapsedRealtime` lega la curva a serie, round e lato.

## Domande aperte

1. Su Android ≤ 11 la scansione richiede il permesso di posizione: accettabile (minSdk 26 resta), visto che il Pixel 8a è su Android recente?
2. Nel player: registrazione **continua per tutto il workout** o **solo durante le hold**? Decide volume (≈480 KB/min a 1000 SPS) e backup.
3. Tempo al picco: zero alla soglia di trazione (quale?) o all’inizio della hold?
4. Curve nel backup JSON, in un export separato, o escluse?
5. Cattura a schermo spento obbligatoria fin dal primo pilota?

## Passi, in ordine

| # | Deliverable | Prerequisiti | Verifica di accettazione |
|---|---|---|---|
| 1 | Risposte alle domande 2–3 e **mockup approvato** (schermata Force + player + diario) | — | Approvazione esplicita del mockup; decisioni scritte in `intervals/docs/DESIGN.md` |
| 2 | Modulo `:opencrimp` nel build; decoder e test spostati da `:core` | — (nessuna schermata) | `./gradlew :core:test :opencrimp:testDebugUnitTest :app:assembleDebug` verde; `:core` non contiene più codice del sensore |
| 3 | `Recorder` e metriche puri: batch multi-campione, rollover u32, duplicati, buchi, picco, TTP, scrittura/lettura della curva | Passo 2; domanda 3 | Test locali con i CSV reali (175 e 1000 SPS): conteggi, Hz e picco coincidono con l’analisi già fatta; pacchetti sintetici con rollover, buco e malformato gestiti senza crash |
| 4 | `ForceLink` + permessi; schermata **Force** in Intervals: scan, connetti, tara, start/stop, live, export CSV | Passi 1–3; sensore via USB; Pixel 8a | Sul Pixel: ≥970 campioni/s a 1000 SPS su 30 s, nessun buco > 2× intervallo tipico; revoca permesso, Bluetooth spento, sensore spento e riconnessione gestiti senza crash; CSV esportato rianalizzato con lo stesso esito |
| 5 | Intervals: tabella Room (riferimento curva, picco, TTP, qualità) + file privato, migrazione, regole di backup | Passo 3; domanda 4 | Test Robolectric: migrazione dalla versione attuale, restore di un backup v1 vecchio, curva mancante mostrata come assente senza crash; cartella curve esclusa dall’Auto Backup |
| 6 | Intervals: card sensore opzionale prima del workout, forza live e picco nel player; foreground service (`connectedDevice` aggiunto a `PlayerService` o servizio della libreria) | Passi 4–5; mockup approvato | Workout campione sul Pixel con sensore: timer invariato con e senza sensore; disconnessione a metà → timer prosegue, registrazione marcata incompleta; Discard elimina la curva |
| 7 | Intervals: curva, picco e TTP nel diario, scelta di serie/round/lato | Passo 6 | Le metriche nel diario coincidono con quelle calcolate dal test del passo 3 sulla stessa curva; serie/round/lato corretti su un workout con due mani |
| 8 | (Futuro) Specifica del protocollo e fixture esportate per la PWA | Passi 3–4 | La PWA, quando esiste, supera gli stessi casi di prova |

## Ricerca eseguita

| Modello effettivo | Input | Output | Cache read | Cache write |
|---|---:|---:|---:|---:|
| `openai-codex/gpt-6.2-sol:high` | 91 595 | 7 686 | 658 036 | 0 |
| `anthropic/claude-opus-5-5:high` | 26 | 13 739 | 464 667 | 69 390 |

Verificati in prima persona: `CONNECTIONS_MAX = 1` e 30 campioni per notifica nel firmware, combinazione dei tipi FGS con `|`, struttura Gradle e file non committati di Intervals. Nessuna prova sul Pixel eseguita.
