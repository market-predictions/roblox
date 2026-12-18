"""Read-only key metadata verification; no creation or deployment."""
from datetime import datetime, timezone
import json
import os
import urllib.request

URL = "https://apis.roblox.com/api-keys/v1/introspect"
EXPECTED_USER = 12222313988

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def assess_expiration(data):
    # Conservative local policy: require an explicit future UTC expiry.
    value = data.get('expirationTimeUtc')
    if not isinstance(value, str):
        return False
    try:
        expiry = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return expiry.utcoffset() is not None and expiry.utcoffset().total_seconds() == 0 and expiry > datetime.now(timezone.utc)
    except (ValueError, OverflowError):
        return False

def assess(data):
    if not isinstance(data, dict):
        return False
    return (type(data.get("authorizedUserId")) is int
            and data["authorizedUserId"] == EXPECTED_USER
            and data.get("enabled") is True
            and data.get("expired") is False
            and assess_expiration(data))

def assess_scope(data):
    # Official scope catalog: legacy-universe:manage, no resource target.
    scopes = data.get("scopes") if isinstance(data, dict) else None
    return (isinstance(scopes, list) and len(scopes) == 1
            and scopes[0] == {"name": "legacy-universe", "operations": ["manage"]})

def main():
    key = os.environ.get("ROBLOX_PROVISIONING_API_KEY")
    if not key:
        raise SystemExit("Missing key")
    request = urllib.request.Request(URL,
        data=json.dumps({"apiKey": key}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect()).open(request, timeout=20) as response:
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ValueError('Response too large')
            data = json.loads(raw)
        passed = assess(data)
    except Exception:
        raise SystemExit("Introspection failed; no response details logged") from None
    if not passed:
        raise SystemExit("Identity or validity not verified")
    if not assess_scope(data):
        raise SystemExit("Expected exclusive management scope not verified")
    print("Expected authorized user, key validity and exclusive management scope verified; creation authorization not proven")

if __name__ == "__main__":
    main()
