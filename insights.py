


def generate_insights(classified_records):
    """Generate understandable security insights from classified cookies."""

    total = len(classified_records)
    high = 0
    medium = 0
    low = 0

    missing_secure = 0
    missing_httponly = 0
    missing_samesite = 0

    for item in classified_records:
        record = item.get("record", item)
        risk = item.get("risk", {})
        level = str(risk.get("level", "")).lower()

        if level == "high":
            high += 1
        elif level == "medium":
            medium += 1
        elif level == "low":
            low += 1

        if not record.get("secure"):
            missing_secure += 1

        if not record.get("httponly"):
            missing_httponly += 1

        samesite = record.get("samesite")
        if not samesite or str(samesite).lower() == "none":
            missing_samesite += 1

    insights = []

    if total == 0:
        insights.append("No cookies were available for analysis.")
    else:
        insights.append(f"A total of {total} cookie(s) were analyzed.")
        insights.append(
            f"Risk distribution: {high} high-risk, "
            f"{medium} medium-risk, and {low} low-risk cookies."
        )

        if high:
            insights.append(
                f"{high} cookie(s) require priority security review."
            )

        missing_counts = {
            "Secure flag": missing_secure,
            "HttpOnly flag": missing_httponly,
            "SameSite protection": missing_samesite,
        }

        most_missing = max(missing_counts, key=missing_counts.get)

        if missing_counts[most_missing] > 0:
            insights.append(
                f"{most_missing} is the most frequently missing "
                "or insufficient protection."
            )

    recommendations = []

    if missing_secure:
        recommendations.append(
            "Set the Secure flag for cookies that should only be "
            "transmitted over HTTPS."
        )

    if missing_httponly:
        recommendations.append(
            "Set HttpOnly on session cookies to prevent JavaScript "
            "from reading them."
        )

    if missing_samesite:
        recommendations.append(
            "Configure an appropriate SameSite value, such as Lax "
            "or Strict, according to application requirements."
        )

    if not recommendations:
        recommendations.append(
            "The checked cookie protections appear configured. "
            "Continue testing the application's overall security."
        )

    return {
        "total_cookies": total,
        "high_risk": high,
        "medium_risk": medium,
        "low_risk": low,
        "insights": insights,
        "recommendations": recommendations,
    }


def print_security_insights(classified_records):
    """Display Phase 4 results in the terminal."""

    result = generate_insights(classified_records)

    print("\n" + "=" * 55)
    print("PHASE 4: SECURITY INSIGHTS AND RECOMMENDATIONS")
    print("=" * 55)

    print("\nSecurity Insights:")
    for insight in result["insights"]:
        print(f"- {insight}")

    print("\nRecommended Actions:")
    for recommendation in result["recommendations"]:
        print(f"- {recommendation}")

    print("\n" + "-" * 55)