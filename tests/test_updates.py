from storage.database import Database
def test_state_persists(tmp_path):
    db=Database(tmp_path/"state.db")
    s=db.load_state(); s["facts"].append({"field":"x","value":1}); db.save_state(s)
    assert db.load_state()["facts"][0]["value"]==1
