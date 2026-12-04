"""Planning view for medical; deterministic calculations live in core.calculator."""
def plan(state):
    return state.get("plan", {}).get("medical", { "status": "insufficient_data" })
