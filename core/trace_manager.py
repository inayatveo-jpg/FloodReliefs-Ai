import json
def format_trace(calls, update_number=None):
    title=f"MODEL CALL TRACE"+(f" — UPDATE {update_number}" if update_number is not None else "")
    lines=["="*50,title,"="*50]
    for i,c in enumerate(calls,1):
        lines += [f"CALL #{i}",f"Provider: {c.get('provider')}",f"Model: {c.get('model')}",f"Area: {c.get('area','reading')}",f"Purpose: {c.get('purpose','message extraction')}", "INPUT:",str(c.get("input","")), "OUTPUT:",str(c.get("output","")),f"Input tokens: {c.get('input_tokens') if c.get('input_tokens') is not None else 'unavailable'}",f"Output tokens: {c.get('output_tokens') if c.get('output_tokens') is not None else 'unavailable'}",f"Total tokens: {c.get('total_tokens') if c.get('total_tokens') is not None else 'unavailable'}",f"Duration: {c.get('duration_seconds')}s",f"Status: {c.get('status')}","-"*50]
    return "\n".join(lines)+"\n"
def totals(calls):
    return {"calls":len(calls),"input_tokens":sum(c["input_tokens"] for c in calls if isinstance(c.get("input_tokens"),int)),"output_tokens":sum(c["output_tokens"] for c in calls if isinstance(c.get("output_tokens"),int)),"total_tokens":sum(c["total_tokens"] for c in calls if isinstance(c.get("total_tokens"),int)),"unavailable_usage_calls":sum(c.get("total_tokens") is None for c in calls)}
