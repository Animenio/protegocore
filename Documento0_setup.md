# Documento 0 — Setup & Assunzioni

> Nota: il documento sorgente (PDF/MD) non è presente nel repository. Questa versione Markdown è una base operativa per applicare le micro‑patch richieste e sarà allineata al testo ufficiale non appena disponibile.

## Amendments

### Rounding policy
“ProtegoCore adotta una rounding policy unica e globale (Half-Up oppure Half-Even), applicata esclusivamente alla quota B. La quota A è sempre calcolata come residuo: A = Totale − B. Invariant: A + B = Totale (in cents).”

### VoP
“Gli esiti VoP (Match / Close Match / No Match) sono trattati come segnali del Behavioral Analyzer; solo ‘No Match’ può innescare uno step-up o un blocco preventivo pre-SCA. VoP non è usato per cambiare importo/beneficiario post-SCA.”
