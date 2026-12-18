"""Read-only key metadata verification; no creation or deployment."""
import json
import os
import urllib.request

URL = "https://apis.roblox.com/api-keys/v1/introspect"
EXPECTED_USER = 12222313988

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def assess(data):
    if not isinstance(data, dict):
        return False
    return (type(data.get("authorizedUserId")) is int
            and data["authorizedUserId"] == EXPECTED_USER
            and data.get("enabled") is True
            and data.get("expired") is False)

def main():
    key = os.environ.get("ROBLOX_PROVISIONING_API_KEY")
    if not key:
        raise SystemExit("Missing key")
    request = urllib.request.Request(URL,
        data=json.dumps({"apiKey": key}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=20) as response:
            data = json.loads(response.read(65537))
        passed = assess(data)
    except Exception:
        raise SystemExit("Introspection failed; no response details logged") from None
    if not passed:
        raise SystemExit("Identity or validity not verified")
    print("Expected authorized user and key validity verified; scopes not verified")

if __name__ == "__main__":
    main()
