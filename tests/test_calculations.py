from core.calculator import food_requirement,vehicle_trips,budget_balance,distribute_families
def test_food_requirement(): assert food_requirement(10,2,5)==100
def test_vehicle_trips(): assert vehicle_trips(1100,500)==3
def test_budget_balance(): assert budget_balance(100,40)==60
def test_family_distribution():
    camps,unplaced=distribute_families(7,[{"name":"A","capacity_families":3},{"name":"B","capacity_families":2}])
    assert [x["assigned_families"] for x in camps]==[3,2] and unplaced==2
