import requests
from flask import current_app


def get_client_ip(request):
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr or "127.0.0.1"


def lookup_ip(ip_address):
    if ip_address in {"127.0.0.1", "::1"} or ip_address.startswith(("10.", "192.168.", "172.")):
        return {"country": "Local Network", "city": "Development"}

    try:
        response = requests.get(
            f"https://ipapi.co/{ip_address}/json/",
            timeout=current_app.config["GEOIP_TIMEOUT_SECONDS"],
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException:
        return {"country": "Unknown", "city": "Unknown"}

    return {
        "country": payload.get("country_name") or "Unknown",
        "city": payload.get("city") or "Unknown",
    }
