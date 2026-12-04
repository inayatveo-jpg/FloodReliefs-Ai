def validate_plan(plan):
    results=[]
    def add(rule,area,ok,actual,required,explanation):
        results.append({"rule_id":rule,"area":area,"result":"PASS" if ok else "WARNING","actual":actual,"required":required,"explanation":explanation,"evidence":[]})
    shelter=plan.get("shelter",{})
    for camp in shelter.get("camps",[]):
        add("SHELTER_CAPACITY","shelter",camp.get("assigned_families",0)<=camp.get("capacity_families",0),camp.get("assigned_families"),f"<= {camp.get('capacity_families')}","Camp allocation must not exceed declared family capacity.")
    food=plan.get("food",{})
    if food.get("required_kg") is not None and food.get("funds_available") is not None and food.get("cost") is not None:
        add("FOOD_BUDGET","food",food["cost"]<=food["funds_available"],food["cost"],f"<= {food['funds_available']}","Food spending must stay within released food-restricted funds.")
    transport=plan.get("transport",{})
    for trip in transport.get("trips",[]):
        add("VEHICLE_CAPACITY","transport",trip["load_kg"]<=trip["capacity_kg"],trip["load_kg"],f"<= {trip['capacity_kg']}","Vehicle load must not exceed stated capacity.")
    return results
