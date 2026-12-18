"""Experimental one-shot creation. Not wired to any active workflow."""
import json
import os
import re
import urllib.request
import urllib.error
from scripts.verify_roblox_key import NoRedirect

URL = "https://apis.roblox.com/universes/v1/universes/create"

ATTEMPT_REF = "refs/tags/provision-dev-12222313988-attempted"


def main(*, create_ref=None):
    """Inactive until a trusted atomic create-only ref store is supplied."""
    if os.environ.get("CONFIRM") != "CREATE_ONE_EMPTY_BASEPLATE":
        raise SystemExit("Creation not confirmed")
    key = os.environ.get("ROBLOX_PROVISIONING_API_KEY")
    if not key:
        raise SystemExit("Missing key")
    request = urllib.request.Request(URL, data=json.dumps({"templatePlaceId": 95206881, "isPublish": False}).encode(),
        headers={"Content-Type": "application/json", "x-api-key": key}, method="POST")
    # Fixed across runs and revisions. Never release, even after a timeout.
    try:
        reserved = create_ref is not None and create_ref(ATTEMPT_REF) is True
    except Exception:
        reserved = False
    if not reserved:
        raise SystemExit("DEV reservation unavailable or already used")
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect()).open(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError()
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ValueError()
            data = json.loads(raw)
        ids = [data.get(k) for k in ("universeId", "rootPlaceId")]
        if not all(type(v) is int and 0 < v < 2**63 for v in ids):
            raise ValueError()
    except urllib.error.HTTPError as error:
        code = error.code
        status = str(code) if type(code) is int and 300 <= code <= 599 else "other"
        raise SystemExit("Creation HTTP " + status + "; reconcile in Creator Hub and do not retry") from None
    except Exception:
        raise SystemExit("Creation outcome unknown; reconcile in Creator Hub and do not retry") from None
    print(json.dumps({"universeId": ids[0], "rootPlaceId": ids[1]}))
    print("Ownership and privacy NOT verified; no deployment authorized")



def reserve_github(ref, *, token, sha):
    """Create only. Never update/delete a marker or retry ambiguous results."""
    if ref != ATTEMPT_REF or not token or not re.fullmatch("[0-9a-f]{40}", sha):
        return False
    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/market-predictions/roblox/git/refs",
            data=json.dumps({"ref": ref, "sha": sha}).encode(),
            headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect()).open(
            req, timeout=15
        ) as response:
            if response.status != 201:
                return False
            raw = response.read(65537)
            if len(raw) > 65536:
                return False
            result = json.loads(raw)
            obj = result["object"]
            return result["ref"] == ref and obj["type"] == "commit" and obj["sha"] == sha
    except Exception:
        return False


if __name__ == "__main__":
    main()
