def evidence_is_supported(text: str, evidence: str) -> bool:
    return bool(evidence and evidence.strip().casefold() in text.casefold())
