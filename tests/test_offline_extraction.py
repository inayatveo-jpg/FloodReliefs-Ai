from core.engine import ReliefEngine
from core.extraction import extract_message


class OfflineClient:
    provider = "none"

    def __init__(self):
        self.calls = []

    def extract(self, _message):
        raise AssertionError("Offline extraction must not call the provider.")


def test_offline_extraction_quotes_evidence_and_keeps_pledge_unavailable():
    message = {
        "message_id": "test-1",
        "sender": "Farhan",
        "date": "2026-12-04",
        "original_text": (
            "A donor has offered PKR 150,000. The amount is pledged but has not yet been received."
        ),
    }

    extraction = extract_message(message, OfflineClient())

    pledge = next(fact for fact in extraction.facts if fact.field == "funds_pledged")
    assert pledge.value == 150000
    assert pledge.unit == "PKR"
    assert pledge.evidence in message["original_text"]
    assert "not yet been received" in pledge.evidence
    assert not any(fact.field == "funds_available" for fact in extraction.facts)
    assert "budget" in extraction.affected_areas


def test_sample_pack_runs_offline_and_surfaces_capacity_conflict_and_constraints(tmp_path, monkeypatch):
    monkeypatch.setattr("core.engine.AIClient", OfflineClient)
    sample_path = "data/messages.txt"
    state = ReliefEngine(tmp_path / "state.db").process_file(sample_path)

    assert state["last_run"]["mode"] == "offline_rules"
    assert state["last_run"]["new_messages"] == 10
    assert state["last_run"]["facts_extracted"] > 0
    assert state["last_run"]["model_calls"] == 0
    assert state["traces"][-1]["totals"]["calls"] == 0
    assert any(conflict["field"] == "meal_capacity_per_day" for conflict in state["conflicts"])
    assert any(fact["field"] == "funds_pledged" and fact["value"] == 150000 for fact in state["facts"])
    assert state["plan"]["budget"]["funding_pools"][0]["status"] == "pledged_not_received"
    assert any(constraint["field"] == "blocked_route" for constraint in state["plan"]["transport"]["constraints"])
    assert state["plan"]["medical"]["facts"]
    assert state["plan"]["shifts"]["schedule"]
