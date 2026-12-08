

import os
import pandas as pd

REQUIRED_COLUMNS = ("name", "value")


def _clean(value):
    """Normalise pandas NaN / empty strings to None."""
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None
    s = str(value).strip()
    if not s or s.lower() == "nan":
        return None
    return s


def _to_bool(value):
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    s = str(value).strip().lower()
    return s in ("1", "true", "yes", "y", "t")


def load_cookies_csv(filepath):
    """
    Reads a CSV of cookie rows and returns a list of record dicts
    compatible with the Phase 1 data structure.
    Raises FileNotFoundError or ValueError on problems.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"CSV file not found: '{filepath}'")

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        raise ValueError(f"Could not parse CSV '{filepath}': {e}")

    df.columns = [c.strip().lower() for c in df.columns]

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            raise ValueError(f"CSV is missing required column '{col}'")

    records = []
    for _, row in df.iterrows():
        records.append({
            "name":     _clean(row.get("name")),
            "value":    _clean(row.get("value")),
            "domain":   _clean(row.get("domain")),
            "path":     _clean(row.get("path")),
            "expires":  _clean(row.get("expires")),
            "max_age":  _clean(row.get("max_age")) or _clean(row.get("max-age")),
            "samesite": _clean(row.get("samesite")),
            "secure":   _to_bool(row.get("secure")),
            "httponly": _to_bool(row.get("httponly")),
            "raw":      "",
        })

    return records