


def find_duplicate_names(classified_records):
    counts = {}
    for item in classified_records:
        name = (item["record"].get("name") or "").strip()
        if not name:
            continue
        counts[name] = counts.get(name, 0) + 1

    return [
        {"name": name, "count": count}
        for name, count in sorted(counts.items())
        if count > 1
    ]


def find_high_risk_clusters(classified_records):
    by_domain = {}
    for item in classified_records:
        if item["risk"]["level"] != "high":
            continue
        domain = (item["record"].get("domain") or "(no domain)").strip() or "(no domain)"
        by_domain[domain] = by_domain.get(domain, 0) + 1

    return [
        {"domain": d, "high_risk_count": c}
        for d, c in sorted(by_domain.items())
        if c >= 2
    ]


def find_unusual_entries(classified_records):
    findings = []
    for item in classified_records:
        rec = item["record"]
        name = rec.get("name") or "(unnamed)"

        if not rec.get("domain"):
            findings.append({
                "name": name,
                "issue": "No Domain attribute specified.",
            })

        value = rec.get("value") or ""
        if len(value) < 4:
            findings.append({
                "name": name,
                "issue": f"Suspiciously short value ('{value}') — weak / guessable token.",
            })
    return findings


def run_all_pattern_checks(classified_records):
    """Runs all pattern checks and returns one combined dict."""
    return {
        "duplicate_names":    find_duplicate_names(classified_records),
        "high_risk_clusters": find_high_risk_clusters(classified_records),
        "unusual_entries":    find_unusual_entries(classified_records),
    }