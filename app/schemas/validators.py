import re
import ipaddress

def validate_device_payload(payload):
    errors = {}
    if not payload.get("device_code"):
        errors["device_code"] = "Device code is required"
    elif not re.fullmatch(r"[A-Za-z0-9_-]{3,50}", payload["device_code"]):
        errors["device_code"] = "Use 3-50 alphanumeric characters, dash, or underscore"

    if not payload.get("name") or not str(payload["name"]).strip():
        errors["name"] = "Name is required"

    ip_address = payload.get("ip_address")
    if ip_address:
        try:
            ipaddress.ip_address(ip_address)
        except ValueError:
            errors["ip_address"] = "Invalid IPv4 address"

    if payload.get("risk_level") not in [None, "low", "medium", "high", "critical"]:
        errors["risk_level"] = "Invalid risk level"

    if payload.get("status") not in [None, "active", "inactive", "quarantined"]:
        errors["status"] = "Invalid status"

    return errors