"""Planning view for shelter; deterministic calculations live in core.calculator."""
def plan(state):
    return state.get("plan", {}).get("shelter", { "status": "insufficient_data" })
