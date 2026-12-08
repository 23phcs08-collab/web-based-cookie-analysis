from cookie_parser import parse_cookie_string
from data_input import get_manual_input, get_file_input
from validators import validate_cookie_record
from csv_loader import load_cookies_csv
from risk_classifier import classify_risk, summarize_risk_counts
from pattern_detector import run_all_pattern_checks
from report import print_full_report, build_summary
from insights import print_security_insights


def _collect_from_csv(filepath):
    """
    Loads structured cookie records directly from a CSV (already parsed
    into record dicts by csv_loader), then runs them through the same
    validator used by the other two input paths.
    """
    try:
        records = load_cookies_csv(filepath)
    except (FileNotFoundError, ValueError) as e:
        print(f"[!] {e}")
        return []

    cookie_records = []
    skipped = 0

    for record in records:
        is_valid, reason = validate_cookie_record(record)
        if is_valid:
            cookie_records.append(record)
        else:
            skipped += 1
            print(f"  [!] Skipped invalid row: {reason} -> name='{record.get('name')}'")

    print(f"\nCollected {len(cookie_records)} valid cookie record(s) from CSV.")
    if skipped:
        print(f"Skipped {skipped} invalid row(s).")

    return cookie_records


def collect_cookies():
    """
    Orchestrates data input for Phase 1.
    Returns a list of validated cookie records (list of dicts).
    """
    print("=" * 60)
    print(" Web-Based Cookie Analysis & Vulnerability Detection")
    print(" Phase 1: Data Input & Setup")
    print("=" * 60)
    print("\nChoose input method:")
    print("  1. Manually type/paste Set-Cookie header lines")
    print("  2. Load from a text file (one Set-Cookie header per line)")
    print("  3. Load from a CSV file (structured columns, e.g. data/raw/cookies.csv)")

    choice = input("\nEnter choice (1, 2, or 3): ").strip()

    if choice == "1":
        raw_lines = get_manual_input()
    elif choice == "2":
        filepath = input("Enter file path (e.g., sample_cookies.txt): ").strip()
        raw_lines = get_file_input(filepath)
    elif choice == "3":
        filepath = input("Enter CSV path (e.g., data/raw/cookies.csv): ").strip()
        return _collect_from_csv(filepath)
    else:
        print("Invalid choice. Defaulting to manual input.")
        raw_lines = get_manual_input()

    cookie_records = []   # list of dicts -> core data structure for this project
    skipped = 0

    for line in raw_lines:
        line = line.strip()
        if not line:
            continue

        parsed = parse_cookie_string(line)
        is_valid, reason = validate_cookie_record(parsed)

        if is_valid:
            cookie_records.append(parsed)
        else:
            skipped += 1
            print(f"  [!] Skipped invalid entry: {reason} -> '{line[:50]}...'")

    print(f"\nCollected {len(cookie_records)} valid cookie record(s).")
    if skipped:
        print(f"Skipped {skipped} invalid/malformed entr{'y' if skipped == 1 else 'ies'}.")

    return cookie_records


def preview_records(records):
    """Simple readable preview of the structured data from Phase 1."""
    if not records:
        print("\nNo records to display.")
        return

    print("\n" + "-" * 60)
    print("STRUCTURED COOKIE DATA (Phase 1 output)")
    print("-" * 60)
    for i, rec in enumerate(records, start=1):
        print(f"\nRecord #{i}")
        for key, value in rec.items():
            print(f"   {key:12}: {value}")


def display_risk_classification(classified_records):
    """
    PHASE 2 display: shows each cookie's risk level and the reasons
    behind it, plus a totals summary across the whole dataset.
    """
    print("\n" + "=" * 60)
    print(" PHASE 2: RISK CLASSIFICATION")
    print("=" * 60)

    for i, item in enumerate(classified_records, start=1):
        name = item["record"].get("name") or "(unnamed)"
        risk = item["risk"]
        print(f"\nRecord #{i} - {name}")
        print(f"   Risk level : {risk['level'].upper()}  (score {risk['score']}/6)")
        for reason in risk["reasons"]:
            print(f"     - {reason}")

    counts = summarize_risk_counts(classified_records)
    print("\n" + "-" * 60)
    print("RISK SUMMARY")
    print("-" * 60)
    print(f"  Low risk    : {counts['low']}")
    print(f"  Medium risk : {counts['medium']}")
    print(f"  High risk   : {counts['high']}")


def display_pattern_findings(classified_records):
    """
    PHASE 2 display: shows the results of the simple pattern checks
    (repeated names, high-risk clusters, unusual individual entries).
    """
    print("\n" + "=" * 60)
    print(" PHASE 2: PATTERN DETECTION")
    print("=" * 60)

    findings = run_all_pattern_checks(classified_records)

    dupes = findings["duplicate_names"]
    print("\nRepeated cookie names:")
    if dupes:
        for d in dupes:
            print(f"   - '{d['name']}' appears {d['count']} times")
    else:
        print("   None found.")

    clusters = findings["high_risk_clusters"]
    print("\nHigh-risk clusters by domain:")
    if clusters:
        for c in clusters:
            print(f"   - {c['domain']}: {c['high_risk_count']} high-risk cookies")
    else:
        print("   None found.")

    unusual = findings["unusual_entries"]
    print("\nUnusual individual entries:")
    if unusual:
        for u in unusual:
            print(f"   - '{u['name']}': {u['issue']}")
    else:
        print("   None found.")

    print("\n" + "-" * 60)
    print("Note: Counting, filtering, frequency checks, and a readable")
    print("summary table are built in Phase 3, right below.")
    print("-" * 60)


def display_insights(classified_records):
    """
    PHASE 4 display: plain-language security insights and recommended
    actions, built from the classified records.
    """
    print_security_insights(classified_records)


def run_pipeline():
    """
    PHASE 4 final integration: the complete workflow in one function --
    INPUT (Phase 1) -> PROCESS (Phase 2) -> ANALYZE (Phase 3) -> DISPLAY
    (Phase 2/3/4 console output), followed by a simple end-to-end check.
    """
    # INPUT -- Phase 1
    records = collect_cookies()
    preview_records(records)

    if not records:
        print("\nNo valid records collected -- stopping before processing.")
        return

    # PROCESS -- Phase 2
    classified = [{"record": r, "risk": classify_risk(r)} for r in records]
    display_risk_classification(classified)
    display_pattern_findings(classified)

    # ANALYZE -- Phase 3
    print_full_report(classified)

    # DISPLAY -- Phase 4 insights
    display_insights(classified)

    # FINAL INTEGRATION CHECK -- simple end-to-end test: every stage
    # should have processed exactly as many records as Phase 1 collected.
    print("\n" + "=" * 60)
    print(" FINAL INTEGRATION CHECK")
    print("=" * 60)
    checks = [
        ("Records collected (Phase 1)", len(records)),
        ("Records classified (Phase 2)", len(classified)),
        ("Records in summary table (Phase 3)", build_summary(classified)["total_cookies"]),
    ]
    all_match = len({count for _, count in checks}) == 1
    for label, count in checks:
        print(f"   {label:38}: {count}")
    status = "PASSED -- all stages processed the same record count" if all_match else "FAILED -- record counts diverged between stages"
    print(f"\n   {status}")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()