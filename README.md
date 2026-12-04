# FloodRelief AI — Smart Disaster Relief Planning System

An evidence-oriented Python/Streamlit starter application for processing incoming flood-relief messages, retaining source text, maintaining SQLite state, calculating deterministic logistics, and recording real provider usage when an LLM is configured.

## Important scope and safety note

This implementation deliberately does **not** invent facts or produce a falsely complete six-area plan. With `LLM_PROVIDER=none`, messages are stored for review and no facts are extracted. The current extraction adapter supports Gemini and OpenAI-compatible chat completions. Extracted facts are accepted only when the model quotes an exact evidence substring from the original message. Conflicting values are retained for review rather than silently choosing the newest. This is a hackathon baseline, not a certified emergency-management system.

The supplied brief's external HackShpere Student Brief/sample message pack was not included, so no sample-pack facts are bundled or assumed. Operational recommendations require review by qualified coordinators.

## Setup

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env  # Windows; on macOS/Linux use cp .env.example .env
```

Set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY`, or `LLM_PROVIDER=openai` with `OPENAI_API_KEY` and optionally `OPENAI_BASE_URL`. Choose a model identifier supported by your provider in `LLM_MODEL`. Keep `.env` private. `LLM_PROVIDER=none` runs offline without pretending to understand natural language.

## Run

Initial batch and later updates use the same command; SQLite state persists between executions:

```bash
python main.py --input data/messages.txt
python main.py --input data/new_message.txt
streamlit run app.py
```

Optional CLI JSON and PDF exports:

```bash
python main.py --input data/messages.txt --json data/plan-export.json --pdf data/plan-report.pdf
```

Separate messages in a TXT file with a line containing `---`. If no separator is present, the complete file is treated as one message. A single execution accepts up to 500 messages; input file size is limited by `MAX_INPUT_BYTES`.

## Architecture

- `core/message_reader.py`: bounded TXT reader and message splitting.
- `core/ai_client.py`: provider adapter; actual token usage is recorded only when returned by provider.
- `core/extraction.py`: Pydantic validation and evidence-substring gate.
- `core/conflict_resolver.py`: conservative conflict retention.
- `core/calculator.py`: deterministic arithmetic and capacity helpers.
- `core/planner.py`: six-area state projection and calculations where inputs exist.
- `core/validator.py`: central validation checks.
- `storage/database.py`: SQLite persistence.
- `app.py`: Streamlit dashboard.
- `main.py`: CLI, independent of Streamlit.

## Incremental updates

Run the same `--input` command with a new TXT file. The engine loads the existing SQLite state, appends the new original message and evidence-backed facts, detects conflicting fields, recalculates the plan projection, and saves state. The baseline currently recalculates the projection as a whole; affected-area-only recalculation and full dependency-aware rollback are not yet implemented.

## Token trace

Every actual successful or failed API request is recorded. Input/output/total token values come from provider usage metadata. Missing metadata is represented as `null`/`unavailable`, never estimated. Offline mode creates no fake model-call entries.

## Tests

```bash
pytest -q
```

## Exports

The dashboard provides a JSON state export and a TXT model trace export. CLI supports JSON export. PDF operational-state export is available through the dashboard and CLI. Rejected-message CSV and dedicated validation exports are not implemented in this baseline.

## Known limitations

- Roman Urdu understanding depends on the configured model; offline mode does not attempt keyword-based extraction.
- Authority-aware supersession, explicit higher-count policies, donor ledgers, full camp allocation constraints, detailed transport routing/cold-chain, medical scheduling, and volunteer optimization need further domain-specific rules and structured schemas.
- PDF export and full dependency-aware incremental recalculation are not implemented.
- Token metadata field names vary by provider; unavailable values remain null.
- Streamlit is intended for trusted local/demo use; add authentication and deployment hardening before exposing it publicly.
