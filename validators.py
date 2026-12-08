

def validate_cookie_record(record):
    """
    Checks a parsed cookie dict for basic completeness/sanity.
    Returns (is_valid: bool, reason: str)
    """
    if record is None:
        return False, "Empty record"

    name = record.get("name")
    value = record.get("value")

    if not name:
        return False, "Missing cookie name"

    if not name.replace("_", "").replace("-", "").isalnum():
        return False, f"Cookie name '{name}' contains invalid characters"

    if value is None or value == "":
        return False, f"Cookie '{name}' has no value"

    samesite = record.get("samesite")
    if samesite is not None and samesite.lower() not in ("strict", "lax", "none"):
        return False, f"Cookie '{name}' has invalid SameSite value '{samesite}'"

    return True, "OK"