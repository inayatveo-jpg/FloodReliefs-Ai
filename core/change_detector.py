def detect_affected_areas(extractions):
    areas=set()
    for e in extractions:
        areas.update(e.affected_areas)
        for f in e.facts: areas.add(f.category)
        for c in e.constraints: areas.add(c.category)
    allowed={"shelter","food","transport","medical","budget","shifts"}
    return sorted(areas & allowed)
