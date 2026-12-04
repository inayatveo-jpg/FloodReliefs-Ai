# Three-minute demo guide

1. **0:00–0:30 — Overview:** Show the FloodRelief AI dashboard and explain the six operational workstreams.
2. **0:30–1:00 — Intake:** Paste/upload a TXT message. Show that original message text is retained.
3. **1:00–1:40 — AI extraction:** Configure a provider in `.env`; process a message containing explicit values and evidence sentences. Show the trace and provider-reported usage. Do not claim extraction in offline mode.
4. **1:40–2:20 — Updates/conflicts:** Submit a second message with a conflicting value. Show both claims retained and conflict flagged for human review.
5. **2:20–3:00 — Calculations/audit:** Demonstrate calculation helper tests, validation warnings, persistent SQLite state, and JSON export. State current limitations honestly.
