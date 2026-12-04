from core.extraction import extract_message
class Broken:
    def extract(self,m): raise RuntimeError("network down")
def test_failed_model_keeps_message_for_review():
    m={"message_id":"x","sender":"A","date":None,"original_text":"Some text"}
    e=extract_message(m,Broken())
    assert e.relevance=="needs_review" and not e.facts
