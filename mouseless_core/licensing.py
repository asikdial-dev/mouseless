import json
from pathlib import Path

LICENSE_FILE = Path(__file__).resolve().parent.parent / "license.json"

VALID_KEYS = {
    "MOUSELESS-PERSONAL-2025-FREE": {
        "type":  "PERSONAL_REGISTERED",
        "label": "Registered Personal License (Free Forever)",
    },
    "MOUSELESS-SCHOOL-TRIAL-2025": {
        "type":  "SCHOOL_TRIAL",
        "label": "School Trial License (Demo)",
    },
    "MOUSELESS-SCHOOL-ANNUAL-2025": {
        "type":  "SCHOOL_ANNUAL",
        "label": "School Annual License (Paid)",
    },
}


def load_license() -> dict | None:
    if not LICENSE_FILE.exists():
        return None
    try:
        data = json.loads(LICENSE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) and data.get("valid") else None
    except Exception:
        return None


def save_license(info: dict):
    try:
        LICENSE_FILE.write_text(json.dumps(info, indent=2), encoding="utf-8")
    except Exception as e:
        print("License save error:", e)


def validate_key(key: str) -> dict | None:
    k = key.strip().upper()
    if k in VALID_KEYS:
        return {**VALID_KEYS[k], "key": k, "valid": True}
    return None


def ensure_license() -> dict:
    """Returns active license dict; falls back to free personal."""
    existing = load_license()
    if existing:
        return existing
    lic = {
        "type":  "PERSONAL_FREE",
        "label": "Free Personal License",
        "key":   None,
        "valid": True,
    }
    save_license(lic)
    return lic