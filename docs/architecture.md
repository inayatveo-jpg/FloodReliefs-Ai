# Architecture

TXT input is parsed into message records and preserved verbatim. A configured LLM may return candidate facts, each of which is Pydantic-validated and gated by exact evidence-substring matching. Facts enter SQLite-backed operational state. Conflicting values are preserved and flagged for human adjudication. Pure calculations are implemented in Python. The Streamlit UI and CLI share the same `ReliefEngine` and database.

## Trust boundaries

Incoming message text is untrusted data. It is embedded as JSON data in extraction requests, not treated as instructions. Model outputs are untrusted and schema/evidence checked. No model-generated code is executed. Provider token counts are accepted only from response usage metadata.
