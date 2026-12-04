from core.conflict_resolver import resolve_facts
def test_conflicts_are_flagged_not_silently_overwritten():
    old=[{"field":"ration_price","value":10,"status":"active"}]
    new=[{"field":"ration_price","value":12}]
    accepted,conflicts=resolve_facts(old,new)
    assert conflicts and conflicts[0]["decision"]=="requires_review"
    assert old[0]["value"]==10

def test_conflicting_claims_in_same_batch_are_flagged():
    incoming=[
        {"field":"meal_capacity_per_day","value":300},
        {"field":"meal_capacity_per_day","value":200},
    ]
    accepted,conflicts=resolve_facts([],incoming)
    assert len(accepted)==1
    assert accepted[0]["value"]==300
    assert len(conflicts)==1
    assert conflicts[0]["incoming"]["value"]==200
