from core.calculator import food_requirement, distribute_families
from core.validator import validate_plan
AREAS=("shelter","food","transport","medical","budget","shifts")

def active_value(facts, field):
    vals=[f for f in facts if f.get("field")==field and f.get("status","active")=="active"]
    return vals[-1].get("value") if vals else None

def build_plan(state):
    facts=state.get("facts",[])
    families=active_value(facts,"total_families")
    days=active_value(facts,"operation_days")
    ration=active_value(facts,"ration_kg_per_family_per_day")
    camps=state.get("camps",[])
    allocated,unplaced=distribute_families(families,camps) if families is not None and camps else ([],families)
    food_kg=food_requirement(families,ration,days) if all(x is not None for x in (families,ration,days)) else None
    price=active_value(facts,"ration_price_per_kg")
    funds=active_value(facts,"food_funds_released")
    cost=food_kg*float(price) if food_kg is not None and price is not None else None
    plan={
      "shelter":{"total_families":families,"camps":allocated,"unplaced_families":unplaced,"status":"calculated" if families is not None else "insufficient_data"},
      "food":{"families":families,"days":days,"ration_kg_per_family_per_day":ration,"required_kg":food_kg,"price_per_kg":price,"cost":cost,"funds_available":funds,"remaining_budget":(funds-cost if funds is not None and cost is not None else None),"status":"calculated" if food_kg is not None else "insufficient_data"},
      "transport":{"vehicles":[],"trips":[],"status":"insufficient_data"},
      "medical":{"requirements":[],"status":"insufficient_data"},
      "budget":{"funding_pools":[],"status":"insufficient_data"},
      "shifts":{"schedule":[],"status":"insufficient_data"}
    }
    return plan,validate_plan(plan)
