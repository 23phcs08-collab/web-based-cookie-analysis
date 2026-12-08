
"""
risk_classifier.py

Classifies cookie records into low, medium, and high risk levels.
"""

LOW_MAX = 1
MEDIUM_MAX = 3


def classify_risk(record):
    """Classify one parsed cookie record."""

    score = 0
    reasons = []

    if not record.get("secure"):
        score += 2
        reasons.append(
            "Secure flag missing — cookie can be sent over plain HTTP"
        )

    if not record.get("httponly"):
        score += 2
        reasons.append(
            "HttpOnly flag missing — readable by JavaScript, "
            "exposed to XSS theft"
        )

    samesite = record.get("samesite")
    samesite_norm = samesite.lower() if samesite else None

    if samesite_norm is None or samesite_norm == "none":
        score += 2
        reasons.append(
            "SameSite missing or None — may increase CSRF exposure"
        )
    elif samesite_norm == "lax":
        score += 1
        reasons.append(
            "SameSite=Lax — Strict offers stronger protection"
        )

    if score <= LOW_MAX:
        level = "low"
    elif score <= MEDIUM_MAX:
        level = "medium"
    else:
        level = "high"

    if not reasons:
        reasons.append(
            "All key protections (Secure, HttpOnly, SameSite=Strict) are set"
        )

    return {
        "level": level,
        "score": score,
        "reasons": reasons
    }


def classify_all(records):
    """Classify a collection of parsed cookie records."""

    results = []

    for record in records:
        result = record.copy()
        result["risk"] = classify_risk(record)
        results.append(result)

    return results


def summarize_risk_counts(records):
    """Count low, medium, and high risk classifications."""

    counts = {
        "low": 0,
        "medium": 0,
        "high": 0
    }

    for record in records:
        risk = record.get("risk")

        if isinstance(risk, dict):
            level = risk.get("level", "").lower()
        else:
            level = str(risk or "").lower()

        if level in counts:
            counts[level] += 1

    return counts