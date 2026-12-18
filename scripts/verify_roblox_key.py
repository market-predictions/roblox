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
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=20) as response:
            data = json.loads(response.read(65537))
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
