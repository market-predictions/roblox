"""Experimental one-shot creation. Not wired to any active workflow."""
import json
import os
import urllib.request
import urllib.error
from scripts.verify_roblox_key import NoRedirect

URL = "https://apis.roblox.com/universes/v1/universes/create"

def main():
    if os.environ.get("CONFIRM") != "CREATE_ONE_EMPTY_BASEPLATE":
        raise SystemExit("Creation not confirmed")
    key = os.environ.get("ROBLOX_PROVISIONING_API_KEY")
    if not key:
        raise SystemExit("Missing key")
    request = urllib.request.Request(URL, data=json.dumps({"templatePlaceId": 95206881}).encode(),
        headers={"Content-Type": "application/json", "x-api-key": key}, method="POST")
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect()).open(request, timeout=30) as response:
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ValueError()
            data = json.loads(raw)
        ids = [data.get(k) for k in ("universeId", "rootPlaceId")]
        if not all(type(v) is int and v > 0 for v in ids):
            raise ValueError()
    except urllib.error.HTTPError as error:
        code = error.code
        status = str(code) if type(code) is int and 300 <= code <= 599 else "other"
        raise SystemExit("Creation HTTP " + status + "; reconcile in Creator Hub before any retry") from None
    except Exception:
        raise SystemExit("Creation outcome unknown; reconcile in Creator Hub before any retry") from None
    print(json.dumps({"universeId": ids[0], "rootPlaceId": ids[1]}))
    print("Ownership and privacy NOT verified; no deployment authorized")

if __name__ == "__main__":
    main()
