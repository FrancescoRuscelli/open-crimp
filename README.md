# Open-Crimp · piattaforma BX

Dinamometro Bluetooth per allenamento con la [piastra marcata BX da 133 × 45 × 4 mm](case/cella-wh-c06-quote.png). Scegli il progetto **in base all’interruttore**:

| [1 · BX con KCD11 a bilanciere](stl/open-crimp-bx-kcd11/) | [2 · BX con linguetta a slitta](stl/open-crimp-wh-c06/) |
|---|---|
| [![BX con bilanciere](stl/open-crimp-bx-kcd11/anteprima.png)](stl/open-crimp-bx-kcd11/) | [![BX con slitta](stl/open-crimp-wh-c06/anteprima.png)](stl/open-crimp-wh-c06/) |
| Premi il bilanciere. KCD11 a scatto nel coperchio. Usa il KCD11 indicato in `MONTAGGIO.md`. | Sposti la linguetta. Slitta **SS12D00G3**, levetta da 3 mm, alloggiata sul piano. |
| Nessuna sede per il filtro. | Sede per filtro opzionale sotto l’ADS1220; può restare vuota. |

**In comune:** stessa base, stesso distanziale doppio da 3 mm, 4 viti M2×14 autofilettanti svasate. Stessa elettronica prevista: ESP32-C3 SuperMini, ADS1220, TP4056 protetto e LiPo 102530. **Per cambiare versione, cambia interruttore, deck e coperchio insieme.** Non ristampare base e distanziale.

Per ciascun kit stampa una base, un `deck` (piano), un `lid` (coperchio) e una `rondelle` (piastrina). Il pezzo `prova` serve solo a verificare gli incastri. Le cartelle `open-crimp/`, `open-crimp-slitta/` e `open-crimp-sottile/` sono per **un’altra piastra**, non per la BX.

[Impostazioni Stratasys F170](stl/LEGGIMI.md) · [Posizione delle quattro torrette](case/bx-verifica-torrette.jpg) · [App web per PC](web/README.md) · [Firmware Open-Crimp USB](firmware/README.md) · [Prova al banco](MONTAGGIO.md#b--prova-al-banco-solo-usb)

**Stato:** verifiche geometriche CAD, non collaudo fisico. Prova a secco senza batteria: niente pressione su resina o fili. Prima prova elettronica solo via USB; alimentazione e carica LiPo da validare sul materiale reale. Non usare per sospendere persone o arrestare cadute.
