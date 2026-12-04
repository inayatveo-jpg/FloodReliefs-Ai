import json, time
from core.message_reader import read_messages
from core.message_normalizer import normalize_message
from core.extraction import extract_message
from core.ai_client import AIClient
from core.conflict_resolver import resolve_facts
from core.planner import build_plan
from core.trace_manager import format_trace, totals
from core.schemas import utc_now
from storage.database import Database

class ReliefEngine:
    def __init__(self,db_path):
        self.db=Database(db_path); self.ai=AIClient()
    def process_file(self,path):
        started=time.monotonic(); messages=read_messages(path)
        if len(messages)>500: raise ValueError("A single batch may contain at most 500 messages")
        state=self.db.load_state()
        before=len(state.get("messages",[])); new_extractions=[]
        state.setdefault("constraints",[])
        accepted_count=0; conflict_count=0
        for raw in messages:
            msg=normalize_message(raw)
            extraction=extract_message(msg,self.ai)
            self.db.add_message(msg,extraction.model_dump())
            state.setdefault("messages",[]).append(msg)
            facts=[f.model_dump() for f in extraction.facts]
            accepted,conflicts=resolve_facts(state.setdefault("facts",[]),facts)
            state["facts"].extend(accepted)
            state["constraints"].extend(c.model_dump() for c in extraction.constraints)
            state.setdefault("conflicts",[]).extend(conflicts)
            accepted_count+=len(accepted); conflict_count+=len(conflicts)
            new_extractions.append(extraction)
        plan,validation=build_plan(state)
        state["plan"]=plan; state["validation"]=validation
        calls=self.ai.calls
        for call in calls:
            call.setdefault("area","reading"); call.setdefault("purpose","structured message extraction")
        trace=format_trace(calls,update_number=(1 if before else None))
        state.setdefault("traces",[]).append({"created_at":utc_now(),"calls":calls,"totals":totals(calls),"text":trace})
        offline=self.ai.provider in ("","none","offline")
        state["last_run"]={
            "status":"completed",
            "mode":"offline_rules" if offline else self.ai.provider,
            "model_calls":len(calls),
            "facts_extracted":sum(len(e.facts) for e in new_extractions),
            "facts_accepted":accepted_count,
            "constraints_extracted":sum(len(e.constraints) for e in new_extractions),
            "conflicts_detected":conflict_count,
            "duration_seconds":round(time.monotonic()-started,3),
            "new_messages":len(messages),
            "affected_areas":sorted({a for e in new_extractions for a in e.affected_areas}),
        }
        self.db.save_state(state)
        return state
