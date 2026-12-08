

from analysis import (
    filter_by_risk_level,
    flag_frequency,
    group_by_domain,
    count_total_cookies,
)


def build_summary(classified_records):
    """
    SUMMARY: pulls totals and a simple trend together into one dict.
    The "trend" here is deliberately simple, as the course brief asks --
    just "which single protection is missing most often across the
    dataset" rather than anything statistical.
    """
    total = count_total_cookies(classified_records)
    freq = flag_frequency(classified_records)

    # simple trend: find the most frequently missing protection
    counts = freq["counts"]
    most_missing_key = max(counts, key=counts.get) if total else None
    # Guard against the "nothing is actually missing" case: max() still
    # returns a key even when every count is 0, which would otherwise
    # misleadingly report a missing protection that isn't missing at all.
    if most_missing_key is not None and counts[most_missing_key] == 0:
        most_missing_key = None
    most_missing_label = {
        "missing_secure": "Secure flag",
        "missing_httponly": "HttpOnly flag",
        "missing_or_weak_samesite": "SameSite protection",
    }.get(most_missing_key)

    domains = group_by_domain(classified_records)
    riskiest_domain = None
    riskiest_domain_high_count = 0
    for domain, info in domains.items():
        high_count = info["risk_counts"]["high"]
        if high_count > riskiest_domain_high_count:
            riskiest_domain = domain
            riskiest_domain_high_count = high_count

    return {
        "total_cookies": total,
        "domain_count": len(domains),
        "flag_frequency": freq,
        "most_missing_protection": most_missing_label,
        "riskiest_domain": riskiest_domain,
        "riskiest_domain_high_count": riskiest_domain_high_count,
    }


def render_table(classified_records):
    """
    READABLE TABLE: builds a simple fixed-width console table listing
    every cookie with its domain, risk level, and score. Pure string
    formatting -- no external table library needed.
    """
    headers = ["NAME", "DOMAIN", "RISK", "SCORE"]
    col_widths = [18, 22, 8, 6]

    def fmt_row(cells):
        return "  ".join(str(c)[:w].ljust(w) for c, w in zip(cells, col_widths))

    lines = [fmt_row(headers), "  ".join("-" * w for w in col_widths)]
    for item in classified_records:
        name = item["record"].get("name") or "(unnamed)"
        domain = item["record"].get("domain") or "(no domain)"
        level = item["risk"]["level"].upper()
        score = f"{item['risk']['score']}/6"
        lines.append(fmt_row([name, domain, level, score]))

    return "\n".join(lines)


def print_full_report(classified_records):
    """
    PHASE 3 entry point: prints the summary and the table together,
    in the same readable-console-output style as Phase 1 and Phase 2.
    """
    summary = build_summary(classified_records)
    freq = summary["flag_frequency"]

    print("\n" + "=" * 60)
    print(" PHASE 3: DATA ANALYSIS & REPRESENTATION")
    print("=" * 60)

    print(f"\nTotal cookies analyzed : {summary['total_cookies']}")
    print(f"Distinct domains seen   : {summary['domain_count']}")

    print("\nFrequency of missing protections:")
    for key, count in freq["counts"].items():
        pct = freq["percentages"][key]
        label = key.replace("_", " ")
        print(f"   {label:28}: {count}/{freq['total']}  ({pct}%)")

    print("\nSimple trends:")
    if summary["most_missing_protection"]:
        print(f"   Most commonly missing  : {summary['most_missing_protection']}")
    if summary["riskiest_domain"]:
        print(
            f"   Highest-risk domain    : {summary['riskiest_domain']} "
            f"({summary['riskiest_domain_high_count']} high-risk cookies)"
        )

    print("\n" + "-" * 60)
    print("COOKIE TABLE")
    print("-" * 60)
    print(render_table(classified_records))

    high_risk = filter_by_risk_level(classified_records, "high")
    if high_risk:
        print(f"\n{len(high_risk)} cookie(s) at HIGH risk -- see table above for details.")

    print("\n" + "-" * 60)
    print("Note: Plain-language security insights are generated next,")
    print("in Phase 4, right below.")
    print("-" * 60)