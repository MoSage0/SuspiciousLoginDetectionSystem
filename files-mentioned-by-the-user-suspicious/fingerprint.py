import hashlib
import json


def normalize_fingerprint(raw_fingerprint):
    if not raw_fingerprint:
        return "unknown-device"

    raw_fingerprint = raw_fingerprint.strip()
    try:
        parsed = json.loads(raw_fingerprint)
        raw_fingerprint = json.dumps(parsed, sort_keys=True, separators=(",", ":"))
    except (TypeError, ValueError):
        pass

    return hashlib.sha256(raw_fingerprint.encode()).hexdigest()[:32]
