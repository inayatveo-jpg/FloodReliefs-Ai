def normalize_message(message: dict) -> dict:
    result=dict(message)
    result["normalized_text"]=" ".join(str(message.get("original_text","")).split())
    return result
