from core.message_reader import parse_messages
def test_parse_single_message():
    x=parse_messages("From: Officer\nDate: 2026-01-01\nFlood affected families: 20")
    assert len(x)==1 and x[0]["sender"]=="Officer"
def test_parse_separated_messages():
    assert len(parse_messages("one\n---\ntwo"))==2
