SUSPICIOUS_THRESHOLD = 60

WEIGHTS = {
    "new_device": 35,
    "new_country": 40,
    "new_ip": 15,
    "recent_failed": 30,
}

RECENT_WINDOW = 5
FAILED_THRESHOLD = 3


def evaluate_login(user, ip_address, geo_data, device_fingerprint):
    previous_logins = list(user.login_history)
    score = 0
    reasons = []

    previous_fingerprints = {login.device_fingerprint for login in previous_logins if login.device_fingerprint}
    previous_countries = {login.country for login in previous_logins if login.country}
    previous_ips = {login.ip_address for login in previous_logins if login.ip_address}

    country = geo_data.get("country")

    if previous_logins and device_fingerprint and device_fingerprint not in previous_fingerprints:
        score += WEIGHTS["new_device"]
        reasons.append("New device fingerprint")

    if previous_logins and country and previous_countries and country not in previous_countries:
        score += WEIGHTS["new_country"]
        reasons.append("New login country")

    if previous_logins and ip_address not in previous_ips:
        score += WEIGHTS["new_ip"]
        reasons.append("New IP address")

    if _recent_failed_attempts(previous_logins) >= FAILED_THRESHOLD:
        score += WEIGHTS["recent_failed"]
        reasons.append("Multiple recent failed attempts")

    status = "Suspicious" if score >= SUSPICIOUS_THRESHOLD else "Legitimate"
    if not reasons:
        reasons.append("Known login pattern")

    return {
        "score": min(score, 100),
        "status": status,
        "reasons": reasons,
    }


def _recent_failed_attempts(previous_logins):
    return sum(1 for login in previous_logins[-RECENT_WINDOW:] if login.login_status == "Failed")
