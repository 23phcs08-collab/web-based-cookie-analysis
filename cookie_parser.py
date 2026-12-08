"""
cookie_parser.py
-----------------
Converts a raw Set-Cookie header string into a structured Python dictionary.

Example input line:
    session_id=abc123; Domain=example.com; Path=/; Secure; HttpOnly; SameSite=Lax

Produces:
    {
        "name": "session_id",
        "value": "abc123",
        "domain": "example.com",
        "path": "/",
        "secure": True,
        "httponly": True,
        "samesite": "Lax",
        "expires": None,
        "raw": "session_id=abc123; Domain=example.com; ..."
    }
"""

# Attributes that are flags (present = True) rather than key=value pairs
FLAG_ATTRIBUTES = {"secure", "httponly"}

# Attributes we specifically track; anything else gets ignored gracefully
KNOWN_ATTRIBUTES = {"domain", "path", "expires", "max-age", "samesite"}


def parse_cookie_string(raw_line):
    """
    Parses a single Set-Cookie header line into a dictionary.
    Uses basic Python data structures only (list, dict) per Phase 1 scope.
    """
    record = {
        "name": None,
        "value": None,
        "domain": None,
        "path": None,
        "expires": None,
        "max_age": None,
        "samesite": None,
        "secure": False,
        "httponly": False,
        "raw": raw_line,
    }

    # Split into individual attribute parts on ';'
    parts = [p.strip() for p in raw_line.split(";") if p.strip()]

    if not parts:
        return record

    # First part is always name=value
    first = parts[0]
    if "=" in first:
        name, value = first.split("=", 1)
        record["name"] = name.strip()
        record["value"] = value.strip()
    else:
        # Malformed first segment (no name=value) -> leave name/value as None
        record["name"] = first.strip()

    # Remaining parts are attributes (either flags or key=value)
    for part in parts[1:]:
        if "=" in part:
            key, val = part.split("=", 1)
            key = key.strip().lower()
            val = val.strip()

            if key == "domain":
                record["domain"] = val
            elif key == "path":
                record["path"] = val
            elif key == "expires":
                record["expires"] = val
            elif key == "max-age":
                record["max_age"] = val
            elif key == "samesite":
                record["samesite"] = val
            # unknown key=value attributes are silently ignored in Phase 1
        else:
            flag = part.strip().lower()
            if flag == "secure":
                record["secure"] = True
            elif flag == "httponly":
                record["httponly"] = True
            # unknown flags ignored in Phase 1

    return record