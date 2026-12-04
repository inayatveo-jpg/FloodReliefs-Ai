from core.validator import validate_plan
def test_vehicle_overload_warns():
    result=validate_plan({"transport":{"trips":[{"load_kg":120,"capacity_kg":100}]}})
    assert result[0]["result"]=="WARNING"
