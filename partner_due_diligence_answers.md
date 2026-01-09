# Due diligence — Risposte standard (Partner)

## C1) Payment partner

**Q (Partner): Come evitate doppie autorizzazioni?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, le richieste sono idempotenti e il bundle è atomico. Compatibilmente con il ruolo di orchestratore, richieste duplicate restituiscono lo stesso esito, riducendo il rischio di doppie autorizzazioni. Senza detenere fondi né fornire servizi regolati, ci limitiamo a coordinare la richiesta verso il provider.

**Q (Partner): Come gestite idempotenza lato provider?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, l’orchestrazione mantiene coerenza tra richiesta e stato del bundle, evitando reinvii non necessari. Compatibilmente con il ruolo di orchestratore, l’idempotenza è allineata alle capacità del provider e agli esiti ricevuti. Senza detenere fondi né fornire servizi regolati, il controllo finale resta al provider.

**Q (Partner): Come segnalate TIMEOUT o casi sospesi?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, i timeout sono gestiti con riconciliazione deterministica fino a hard‑timeout e sono tracciati nell’audit trail. Compatibilmente con il ruolo di orchestratore, segnaliamo stati sospesi e casi da escalation operativa. Senza detenere fondi né fornire servizi regolati, non interveniamo sui fondi ma sullo stato informativo.

## C2) Partner assicurativo

**Q (Partner): Come garantite che il premio venga sempre allocato correttamente?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, il bundle è progettato per essere atomico e la registrazione interna è coerente con le componenti previste. Compatibilmente con il ruolo di orchestratore, l’allocazione del premio è parte del posting interno verificabile. Senza detenere fondi né fornire servizi regolati, parliamo di registrazione logica, non di custodia.

**Q (Partner): Come dimostrate che non esistono premi “persi”?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, la tracciabilità del bundle e l’audit trail consentono di ricostruire ogni componente. Compatibilmente con il ruolo di orchestratore, eventuali mismatch sono individuabili tramite riconciliazione. Senza detenere fondi né fornire servizi regolati, la prova è contabile interna.

**Q (Partner): Come gestite errori operativi rari?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, gli errori non risolvibili automaticamente vengono escalati e documentati. Compatibilmente con il ruolo di orchestratore, l’escalation serve a gestire eccezioni senza alterare la coerenza interna. Senza detenere fondi né fornire servizi regolati, le azioni sono informative e procedurali.

## C3) Governance tecnica

**Q (Partner): Chi può modificare le regole?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, le regole sono definite dal partner/operatore e gestite tramite processi di governance concordati. Compatibilmente con il ruolo di orchestratore, Protego applica regole esplicite, non le decide autonomamente. Senza detenere fondi né fornire servizi regolati, l’autorità resta ai soggetti titolari delle policy.

**Q (Partner): Come versionate il comportamento?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, le modifiche sono versionate e documentate per garantire tracciabilità delle regole applicate. Compatibilmente con il ruolo di orchestratore, ciò consente di ricostruire il comportamento in vigore in un dato periodo. Senza detenere fondi né fornire servizi regolati, la versione è parte della governance tecnica.

**Q (Partner): Come testate le modifiche prima del rilascio?**
**A (ProtegoPay):** Nel perimetro dei flussi Protego, le modifiche sono validate con test interni e verifiche di coerenza prima del rilascio. Compatibilmente con il ruolo di orchestratore, l’obiettivo è mantenere determinismo e ridurre regressioni. Senza detenere fondi né fornire servizi regolati, la validazione è tecnica e non sostituisce audit esterni.
