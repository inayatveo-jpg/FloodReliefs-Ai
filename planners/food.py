"""Planning view for food; deterministic calculations live in core.calculator."""
def plan(state):
    return state.get("plan", {}).get("food", { "status": "insufficient_data" })
