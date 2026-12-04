from core.conflict_resolver import resolve_facts
def test_conflicts_are_flagged_not_silently_overwritten():
    old=[{"field":"ration_price","value":10,"status":"active"}]
    new=[{"field":"ration_price","value":12}]
    accepted,conflicts=resolve_facts(old,new)
    assert conflicts and conflicts[0]["decision"]=="requires_review"
    assert old[0]["value"]==10
