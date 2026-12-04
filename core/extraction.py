from core.schemas import Extraction, Fact, Constraint
from core.offline_extraction import extract_offline_message

def extract_message(message, ai_client):
    if getattr(ai_client, "provider", None) in ("", "none", "offline"):
        return extract_offline_message(message)

    payload=None
    error=None
    try: payload=ai_client.extract(message)
    except Exception as e: error=str(e)
    if payload is None:
        return Extraction(message_id=message["message_id"],sender=message.get("sender"),message_date=message.get("date"),language="unknown",relevance="needs_review",reasoning_summary=("No LLM configured; message retained for human review." if not error else f"AI extraction failed; retained for review: {error}"))
    payload=dict(payload)
    payload["message_id"]=message["message_id"]
    valid_facts=[]
    for item in payload.get("facts",[]):
        item=dict(item); item.setdefault("source_message",message["message_id"])
        evidence=str(item.get("evidence") or "")
        if evidence and evidence.lower() in message["original_text"].lower():
            valid_facts.append(Fact(**item))
    valid_constraints=[]
    for item in payload.get("constraints",[]):
        item=dict(item); item.setdefault("source_message",message["message_id"])
        ev=str(item.get("evidence") or "")
        if ev and ev.lower() in message["original_text"].lower(): valid_constraints.append(Constraint(**item))
    payload["facts"]=valid_facts; payload["constraints"]=valid_constraints
    payload["affected_areas"]=[a for a in payload.get("affected_areas",[]) if a in ("shelter","food","transport","medical","budget","shifts")]
    payload["raw_output"]=str(payload)
    return Extraction(**payload)
