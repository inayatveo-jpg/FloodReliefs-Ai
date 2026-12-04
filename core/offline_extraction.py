import re

from core.schemas import AREAS, Constraint, Extraction, Fact


def _number(value):
    return int(value.replace(",", ""))


def _sentence(text, start, end):
    left = max((text.rfind(mark, 0, start) for mark in ".!?"), default=-1) + 1
    right_candidates = [position for mark in ".!?" if (position := text.find(mark, end)) >= 0]
    right = min(right_candidates) + 1 if right_candidates else len(text)
    return text[left:right].strip()


def extract_offline_message(message):
    text = message.get("original_text", "")
    message_id = message["message_id"]
    facts = []
    constraints = []

    def add_fact(field, value, category, evidence, unit=None, valid_from=None):
        facts.append(
            Fact(
                field=field,
                value=value,
                unit=unit,
                category=category,
                evidence=evidence,
                confidence=0.95,
                valid_from=valid_from or message.get("date"),
                source_message=message_id,
            )
        )

    def add_numbers(pattern, field, category, unit=None):
        for match in re.finditer(pattern, text, re.IGNORECASE):
            add_fact(
                field,
                _number(match.group("value")),
                category,
                match.group(0),
                unit,
            )

    add_numbers(r"\b(?P<value>\d[\d,]*)\s+famil(?:y|ies)\b", "total_families", "shelter", "families")
    add_numbers(
        r"\b(?P<value>\d[\d,]*)\s+(?:empty\s+)?rooms?\b(?:\s+available(?:\s+for\s+additional\s+families)?)?",
        "available_rooms",
        "shelter",
        "rooms",
    )
    add_numbers(r"\b(?P<value>\d[\d,]*)\s+doctors?\b", "doctors_available", "medical", "people")
    add_numbers(r"\b(?P<value>\d[\d,]*)\s+nurses?\b", "nurses_available", "medical", "people")
    add_numbers(r"\b(?P<value>\d[\d,]*)\s+vans?\b", "vehicles_available", "transport", "vehicles")
    add_numbers(
        r"\b(?:each|per)\s+van\s+can\s+carry\s+(?P<value>\d[\d,]*)\s+people\s+per\s+trip\b",
        "vehicle_capacity_per_trip",
        "transport",
        "people per vehicle per trip",
    )
    add_numbers(
        r"\b(?P<value>\d[\d,]*)\s+(?:meal\s+)?packets?\s+per\s+day\b",
        "meal_capacity_per_day",
        "food",
        "packets per day",
    )
    add_numbers(
        r"\b(?P<value>\d[\d,]*)\s+people\s+need\s+meals\b",
        "people_needing_meals",
        "food",
        "people",
    )
    add_numbers(
        r"\bdistributed\s+(?P<value>\d[\d,]*)\s+food packages?\b",
        "food_packages_distributed",
        "food",
        "packages",
    )
    add_numbers(
        r"\bspace\s+for\s+(?P<value>\d[\d,]*)\s+people\b",
        "shelter_capacity_people",
        "shelter",
        "people",
    )

    for match in re.finditer(r"\b(?:PKR|Rs\.?)\s*(?P<value>\d[\d,]*)\b", text, re.IGNORECASE):
        evidence = _sentence(text, match.start(), match.end())
        pledge_status = re.search(
            r"\b(?:pledge|pledged)\b[^.!?]*\bnot yet (?:been )?received\b",
            text[match.end():],
            re.IGNORECASE,
        )
        if pledge_status:
            sentence_start = max(
                (text.rfind(mark, 0, match.start()) for mark in ".!?"),
                default=-1,
            ) + 1
            evidence = text[sentence_start:match.end() + pledge_status.end()].strip()
            add_fact("funds_pledged", _number(match.group("value")), "budget", evidence, "PKR")
        elif re.search(r"\b(?:pledge|pledged)\b", evidence, re.IGNORECASE):
            add_fact("funds_pledged", _number(match.group("value")), "budget", evidence, "PKR")

    supplies = (
        ("first-aid kits", "medical"),
        ("basic medicines", "medical"),
        ("refrigerator", "medical"),
        ("clean drinking water", "shelter"),
        ("drinking water", "shelter"),
        ("hygiene kits", "shelter"),
        ("blankets", "shelter"),
    )
    for match in re.finditer(r"[^.!?]+(?:[.!?]|$)", text, re.DOTALL):
        sentence = match.group(0).strip()
        if not re.search(r"\b(?:need|needs|needed|require|requires|required)\b", sentence, re.IGNORECASE):
            continue
        lowered = sentence.lower()
        for supply, category in supplies:
            if supply in lowered and not (
                supply == "drinking water" and "clean drinking water" in lowered
            ):
                field = "requested_supply_" + re.sub(r"[^a-z0-9]+", "_", supply).strip("_")
                add_fact(field, supply, category, sentence)

    for match in re.finditer(
        r"\bfrom\s+(?P<start>\d{1,2}(?::\d{2})?\s*[AP]M)\s+to\s+(?P<end>\d{1,2}(?::\d{2})?\s*[AP]M)\b",
        text,
        re.IGNORECASE,
    ):
        evidence = _sentence(text, match.start(), match.end())
        shift = {
            "start": " ".join(match.group("start").upper().split()),
            "end": " ".join(match.group("end").upper().split()),
            "sender": message.get("sender"),
            "date": message.get("date"),
        }
        add_fact(
            f"volunteer_shift_{message_id.lower()}",
            shift,
            "shifts",
            evidence,
            "time range",
        )

    skill_matches = list(re.finditer(r"\b(?:first aid|register families|organize donated supplies)\b", text, re.IGNORECASE))
    if skill_matches:
        evidence = text[skill_matches[0].start():skill_matches[-1].end()]
        add_fact(
            f"volunteer_skills_{message_id.lower()}",
            [match.group(0).lower() for match in skill_matches],
            "shifts",
            evidence,
        )

    for pattern, field, value, category, description in (
        (
            r"\broad\b[^.!?]{0,100}\bblocked\b",
            "blocked_route",
            "blocked",
            "transport",
            "This route is reported blocked; do not route vehicles through it.",
        ),
        (
            r"\bdo not send vehicles through[^.!?]*",
            "route_avoidance",
            "avoid",
            "transport",
            "The message explicitly says not to send vehicles through this route.",
        ),
        (
            r"\bonly after confirming availability[^.!?]*",
            "shelter_confirmation_required",
            "confirm availability first",
            "shelter",
            "Confirm availability with the shelter coordinator before assigning people.",
        ),
    ):
        for match in re.finditer(pattern, text, re.IGNORECASE):
            evidence = match.group(0).strip()
            constraints.append(
                Constraint(
                    field=field,
                    value=value,
                    description=description,
                    evidence=evidence,
                    category=category,
                    source_message=message_id,
                )
            )

    affected = {fact.category for fact in facts}
    affected.update(constraint.category for constraint in constraints)
    return Extraction(
        message_id=message_id,
        sender=message.get("sender"),
        message_date=message.get("date"),
        language="unknown",
        relevance="relevant" if facts or constraints else "needs_review",
        facts=facts,
        constraints=constraints,
        affected_areas=[area for area in AREAS if area in affected],
        reasoning_summary=(
            f"Offline rules extracted {len(facts)} evidence-backed fact(s) and "
            f"{len(constraints)} constraint(s). Unrecognized claims remain for human review; "
            "no external model call was made."
            if facts or constraints
            else "No supported offline rule matched; the original message is retained for human review."
        ),
        raw_output="offline-rules",
    )
