from datetime import datetime
def resolve_facts(existing, incoming):
    """Conservative default: preserve both claims; never infer authority from recency alone."""
    accepted=[]; flagged=[]
    observed=list(existing)
    for fact in incoming:
        matches=[
            x for x in observed
            if x.get("field")==fact.get("field")
            and x.get("status","active") in ("active","conflict_candidate")
        ]
        if not matches:
            fact["status"]="active"; accepted.append(fact); observed.append(fact); continue
        same=[x for x in matches if x.get("value")==fact.get("value")]
        if same:
            fact["status"]="duplicate"; accepted.append(fact); continue
        fact["status"]="conflict_candidate"
        flagged.append({"field":fact.get("field"),"incoming":fact,"existing":matches,"decision":"requires_review","reason":"Conflicting claims retained; no explicit supersession or authority rule was established."})
        observed.append(fact)
        continue
    return accepted,flagged
