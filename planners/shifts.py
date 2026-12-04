"""Planning view for shifts; deterministic calculations live in core.calculator."""
def plan(state):
    return state.get("plan", {}).get("shifts", { "status": "insufficient_data" })
