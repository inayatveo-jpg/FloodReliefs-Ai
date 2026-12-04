"""Planning view for budget; deterministic calculations live in core.calculator."""
def plan(state):
    return state.get("plan", {}).get("budget", { "status": "insufficient_data" })
