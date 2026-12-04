from math import ceil
def food_requirement(families, ration_kg_per_family_per_day, days):
    vals=(families,ration_kg_per_family_per_day,days)
    if any(v is None for v in vals): return None
    if any(float(v)<0 for v in vals): raise ValueError("Food inputs cannot be negative")
    return float(families)*float(ration_kg_per_family_per_day)*float(days)
def vehicle_trips(weight_kg, capacity_kg):
    if weight_kg<0 or capacity_kg<=0: raise ValueError("Weight must be nonnegative and capacity positive")
    return ceil(weight_kg/capacity_kg)
def budget_balance(released, allocated):
    if released<0 or allocated<0: raise ValueError("Amounts cannot be negative")
    return released-allocated
def distribute_families(families, camps):
    remaining=int(families); result=[]
    for camp in camps:
        cap=max(0,int(camp["capacity_families"]))
        assigned=min(remaining,cap)
        result.append({**camp,"assigned_families":assigned,"remaining_capacity":cap-assigned})
        remaining-=assigned
    return result,remaining
