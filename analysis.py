


def filter_by_risk_level(classified_records, level):
    """
    FILTERING: returns only the cookies at one risk level
    (e.g. pull out every HIGH risk cookie for a closer look).
    """
    return [item for item in classified_records if item["risk"]["level"] == level]


def flag_frequency(classified_records):
    """
    FREQUENCY CHECK: counts, across the whole dataset, how many cookies
    are missing each individual protection. This is a loop + conditions,
    same as Phase 2, but counting occurrences rather than scoring.
    """
    counts = {
        "missing_secure": 0,
        "missing_httponly": 0,
        "missing_or_weak_samesite": 0,
    }
    total = len(classified_records)

    for item in classified_records:
        record = item["record"]
        if not record.get("secure"):
            counts["missing_secure"] += 1
        if not record.get("httponly"):
            counts["missing_httponly"] += 1
        samesite = record.get("samesite")
        samesite_norm = samesite.lower() if samesite else None
        if samesite_norm is None or samesite_norm == "none":
            counts["missing_or_weak_samesite"] += 1

    # attach a percentage alongside each raw count -- still simple counting,
    # just expressed two ways
    percentages = {}
    for key, count in counts.items():
        percentages[key] = round((count / total) * 100, 1) if total else 0.0

    return {"counts": counts, "percentages": percentages, "total": total}


def group_by_domain(classified_records):
    """
    STRUCTURED FORMAT: organizes the flat list of classified cookies into
    a dictionary keyed by domain, each holding its own cookie list and a
    per-domain risk count. This is the "structured formats" requirement --
    the same records, reshaped for a different kind of question
    ("what does domain X look like?") instead of "what does cookie Y look like?".
    """
    grouped = {}
    for item in classified_records:
        domain = item["record"].get("domain") or "(no domain)"
        if domain not in grouped:
            grouped[domain] = {"cookies": [], "risk_counts": {"low": 0, "medium": 0, "high": 0}}
        grouped[domain]["cookies"].append(item)
        level = item["risk"]["level"]
        grouped[domain]["risk_counts"][level] += 1
    return grouped


def count_total_cookies(classified_records):
    """Simple COUNTING: how many cookies were analyzed in total."""
    return len(classified_records)