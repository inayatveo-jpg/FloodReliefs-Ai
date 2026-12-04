from core.calculator import food_requirement, distribute_families
from core.validator import validate_plan
AREAS=("shelter","food","transport","medical","budget","shifts")

def active_value(facts, field):
    vals=[f for f in facts if f.get("field")==field and f.get("status","active")=="active"]
    return vals[-1].get("value") if vals else None

def build_plan(state):
    facts=state.get("facts",[])
    constraints=state.get("constraints",[])
    def area_facts(area):
        return [f for f in facts if f.get("category")==area and f.get("status","active")=="active"]
    def area_constraints(area):
        return [c for c in constraints if c.get("category")==area]
    def review_status(area):
        return "evidence_review" if area_facts(area) or area_constraints(area) else "insufficient_data"

    families=active_value(facts,"total_families")
    days=active_value(facts,"operation_days")
    ration=active_value(facts,"ration_kg_per_family_per_day")
    camps=state.get("camps",[])
    allocated,unplaced=distribute_families(families,camps) if families is not None and camps else ([],families)
    food_kg=food_requirement(families,ration,days) if all(x is not None for x in (families,ration,days)) else None
    price=active_value(facts,"ration_price_per_kg")
    funds=active_value(facts,"food_funds_released")
    cost=food_kg*float(price) if food_kg is not None and price is not None else None
    pledges=[
        {"amount":f.get("value"),"currency":f.get("unit"),"status":"pledged_not_received","evidence":f.get("evidence"),"source_message":f.get("source_message")}
        for f in area_facts("budget") if f.get("field")=="funds_pledged"
    ]
    shifts=[
        {"availability":f.get("value"),"evidence":f.get("evidence"),"source_message":f.get("source_message")}
        for f in facts
        if f.get("field","").startswith("volunteer_shift_") and f.get("status","active")=="active"
    ]
    plan={
      "shelter":{"total_families":families,"camps":allocated,"unplaced_families":unplaced,"facts":area_facts("shelter"),"constraints":area_constraints("shelter"),"status":"calculated" if families is not None else review_status("shelter")},
      "food":{"families":families,"days":days,"ration_kg_per_family_per_day":ration,"required_kg":food_kg,"price_per_kg":price,"cost":cost,"funds_available":funds,"remaining_budget":(funds-cost if funds is not None and cost is not None else None),"facts":area_facts("food"),"constraints":area_constraints("food"),"status":"calculated" if food_kg is not None else review_status("food")},
      "transport":{"vehicles":[],"trips":[],"facts":area_facts("transport"),"constraints":area_constraints("transport"),"status":review_status("transport")},
      "medical":{"requirements":[],"facts":area_facts("medical"),"constraints":area_constraints("medical"),"status":review_status("medical")},
      "budget":{"funding_pools":pledges,"facts":area_facts("budget"),"constraints":area_constraints("budget"),"status":review_status("budget")},
      "shifts":{"schedule":shifts,"facts":area_facts("shifts"),"constraints":area_constraints("shifts"),"status":review_status("shifts")}
    }
    return plan,validate_plan(plan)
