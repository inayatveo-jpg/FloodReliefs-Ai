"""Planning view for transport; deterministic calculations live in core.calculator."""
def plan(state):
    return state.get("plan", {}).get("transport", { "status": "insufficient_data" })
