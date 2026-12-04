from datetime import datetime
def resolve_facts(existing, incoming):
    """Conservative default: preserve both claims; never infer authority from recency alone."""
    accepted=[]; flagged=[]
    for fact in incoming:
        matches=[x for x in existing if x.get("field")==fact.get("field") and x.get("status","active")=="active"]
        if not matches:
            fact["status"]="active"; accepted.append(fact); continue
        same=[x for x in matches if x.get("value")==fact.get("value")]
        if same:
            fact["status"]="duplicate"; accepted.append(fact); continue
        fact["status"]="conflict_candidate"; flagged.append({"field":fact.get("field"),"incoming":fact,"existing":matches,"decision":"requires_review","reason":"Conflicting claims retained; no explicit supersession or authority rule was established."})
    return accepted,flagged
