


def find_duplicate_names(classified_records):
    """Flags cookie names that appear more than once in one scan."""
    name_counts = {}
    for item in classified_records:
        name = item["record"].get("name")
        if not name:
            continue
        name_counts[name] = name_counts.get(name, 0) + 1

    duplicates = []
    for name, count in name_counts.items():
        if count > 1:
            duplicates.append({"name": name, "count": count})
    return duplicates


def find_high_risk_clusters(classified_records, min_cluster=2):
    """Flags domains that have multiple HIGH risk cookies."""
    domain_high_counts = {}
    for item in classified_records:
        if item["risk"]["level"] != "high":
            continue
        domain = item["record"].get("domain") or "(no domain)"
        domain_high_counts[domain] = domain_high_counts.get(domain, 0) + 1

    clusters = []
    for domain, count in domain_high_counts.items():
        if count >= min_cluster:
            clusters.append({"domain": domain, "high_risk_count": count})
    return clusters


def find_unusual_entries(classified_records, short_value_length=6):
    """Flags individual records with no domain, or a suspiciously short value."""
    unusual = []
    for item in classified_records:
        record = item["record"]
        name = record.get("name") or "(unnamed)"

        if not record.get("domain"):
            unusual.append({"name": name, "issue": "No domain specified"})

        value = record.get("value") or ""
        if 0 < len(value) < short_value_length:
            unusual.append({
                "name": name,
                "issue": f"Unusually short value ({len(value)} chars) \u2014 weak token",
            })

    return unusual


def run_all_pattern_checks(classified_records):
    """Runs every pattern check and returns one combined results dict."""
    return {
        "duplicate_names": find_duplicate_names(classified_records),
        "high_risk_clusters": find_high_risk_clusters(classified_records),
        "unusual_entries": find_unusual_entries(classified_records),
    }