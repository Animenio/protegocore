# FAQ tecniche — Incubatori (Pacchetto Protego)

## A1) Architettura & affidabilità

**D: Come garantite che un deposito non venga “splittato a metà”?**
R: Nel perimetro dei flussi Protego, il sistema è progettato per orchestrare un bundle atomico: o l’intero deposito è approvato e registrato, oppure viene rifiutato senza posting parziali. L’obiettivo è evitare split incompleti e mantenere coerenza contabile interna. Compatibilmente con il ruolo di orchestratore, la logica è all‑or‑nothing e non prevede quote “a metà” nella registrazione interna.

**D: Cosa succede se il provider di pagamento non risponde?**
R: Nel perimetro dei flussi Protego, un mancato responso del provider porta a uno stato di timeout, che viene gestito con riconciliazione deterministica fino a un hard‑timeout. Senza detenere fondi né fornire servizi regolati, il sistema segnala lo stato sospeso e mantiene traccia dell’esito in audit trail. Eventuali casi non risolvibili automaticamente vengono escalati secondo procedure operative.

**D: Come gestite i retry senza doppie scritture?**
R: Nel perimetro dei flussi Protego, le richieste sono trattate come idempotenti: richieste duplicate restituiscono lo stesso esito. Compatibilmente con il ruolo di orchestratore, ciò evita doppie autorizzazioni e doppie registrazioni interne. La registrazione è coerente con lo stato finale del bundle.

**D: Come dimostrate che il sistema è deterministico?**
R: Il sistema è progettato per decisioni deterministiche basate su regole esplicite (limiti e cooldown) e su stati tracciati. Nel perimetro dei flussi Protego, a parità di input e contesto, l’esito atteso è ripetibile. La tracciabilità consente di ricostruire il perché di una decisione a posteriori.

## A2) Controlli utente

**D: Quali limiti applicate e quando?**
R: Nel perimetro dei flussi Protego, il gate applica limiti deterministici (ad esempio limiti settimanali) e un cooldown adattivo basato su attività recente. Le verifiche avvengono ex‑ante, prima di avviare il pagamento verso il conto OMNIBUS. Compatibilmente con il ruolo di orchestratore, il gate decide l’ammissibilità del deposito.

**D: Chi decide i limiti?**
R: I limiti sono definiti da policy e configurazioni approvate dall’operatore/partner nel perimetro Protego. Il sistema è progettato per applicare regole esplicite, non per crearle autonomamente. Senza detenere fondi né fornire servizi regolati, Protego esegue le regole concordate.

**D: L’utente può aggirarli?**
R: Nel perimetro dei flussi Protego, il gate è posto prima dell’esecuzione del pagamento e quindi impedisce il proseguimento del deposito quando le regole non sono soddisfatte. Ciò non implica un blocco universale fuori perimetro. Il sistema è progettato per ridurre l’elusione entro i canali Protego.

**D: Cosa succede durante il cooldown?**
R: Durante il cooldown, nel perimetro dei flussi Protego, il gate respinge le richieste che non rispettano la finestra temporale. Il sistema mantiene traccia del motivo della decisione e dello stato finale. Compatibilmente con il ruolo di orchestratore, l’utente riceve un esito coerente con la policy.

## A3) Audit & tracciabilità

**D: Che tipo di audit trail esiste?**
R: Nel perimetro dei flussi Protego, ogni deposito genera un audit trail delle decisioni e degli stati del bundle. La registrazione è pensata per essere verificabile e ricostruibile senza esporre dettagli implementativi sensibili. Senza detenere fondi né fornire servizi regolati, l’audit trail supporta diligence e verifiche interne.

**D: Potete ricostruire una decisione a posteriori?**
R: Sì, nel perimetro dei flussi Protego la decisione è ricostruibile tramite l’audit trail e lo stato del bundle. Le motivazioni sono legate a regole esplicite (limiti/cooldown) e a stati osservabili. Compatibilmente con il ruolo di orchestratore, ciò consente spiegazioni a posteriori.

**D: Ogni evento è tracciato?**
R: Il sistema è progettato per tracciare i passaggi rilevanti della richiesta (gate, esito provider, posting interno, escalation). Nel perimetro dei flussi Protego, questo fornisce un percorso completo per ogni deposito. Non vengono promesse coperture assolute fuori perimetro.

## A4) Scalabilità & MVP

**D: Cosa è incluso nell’MVP?**
R: Nel perimetro dei flussi Protego, l’MVP include gate deterministico, orchestrazione del bundle atomico, idempotenza, riconciliazione dei timeout e audit trail. Compatibilmente con il ruolo di orchestratore, copre la catena decisionale e la registrazione interna verificabile.

**D: Cosa NON è incluso?**
R: L’MVP non include settlement esterno, payout verso merchant/fund, né automazioni regolatorie o consulenza. Senza detenere fondi né fornire servizi regolati, Protego non è custode e non sostituisce funzioni di payment institution.

**D: Quali assunzioni fate sul provider?**
R: Si assume che il provider di pagamento gestisca l’esecuzione verso il conto OMNIBUS e fornisca esiti affidabili. Nel perimetro dei flussi Protego, la riconciliazione gestisce i timeout ma dipende dai segnali del provider. Compatibilmente con il ruolo di orchestratore, le decisioni si basano su tali risposte.
