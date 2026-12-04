import re
from pathlib import Path
from config import MAX_INPUT_BYTES
from core.schemas import new_id

def read_messages(path: str | Path):
    p = Path(path)
    if not p.is_file(): raise FileNotFoundError(f"Input file not found: {p}")
    if p.stat().st_size > MAX_INPUT_BYTES: raise ValueError("Input file exceeds configured size limit")
    text = p.read_text(encoding="utf-8-sig")
    return parse_messages(text)

def parse_messages(text: str):
    # Accept explicit separators or treat the complete text as one message.
    chunks = re.split(r'(?m)^\s*(?:-{3,}|={3,}|\[MESSAGE\])\s*$', text)
    out=[]
    for chunk in chunks:
        chunk=chunk.strip()
        if not chunk: continue
        sender = None
        date = None
        m=re.search(r'(?im)^\s*(?:from|sender)\s*:\s*(.+)$',chunk)
        if m: sender=m.group(1).strip()
        m=re.search(r'(?im)^\s*date\s*:\s*(.+)$',chunk)
        if m: date=m.group(1).strip()
        out.append({"message_id":new_id(),"sender":sender,"date":date,"source_type":"text","original_text":chunk})
    return out
