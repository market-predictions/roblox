import json
import os
import urllib.request
import urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def main():
    if os.environ.get("CONFIRM") != "CREATE_PRIVATE_DEV":
        raise SystemExit("Explicit confirmation required")
    template = int(os.environ["TEMPLATE_PLACE_ID"])
    if template <= 0:
        raise SystemExit("Invalid template ID")
    key = os.environ.get("ROBLOX_PROVISIONING_API_KEY")
    if not key:
        raise SystemExit("Missing provisioning secret")
    req = urllib.request.Request(
        "https://apis.roblox.com/universes/v1/universes/create",
        data=json.dumps({"templatePlaceIdToUse": template}).encode(),
        headers={"x-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"HTTP {exc.code}; inspect Creator Hub before retrying") from None
    except Exception:
        raise SystemExit("Uncertain outcome; inspect Creator Hub before retrying") from None
    ids = {k: result[k] for k in ("universeId", "rootPlaceId", "placeId")
           if type(result.get(k)) is int and result[k] > 0}
    print(json.dumps(ids))
    if "universeId" not in ids or not ({"rootPlaceId", "placeId"} & ids.keys()):
        raise SystemExit("Unexpected response; inspect Creator Hub before retrying")
    print("Creation response received; verify ownership and privacy in Creator Hub")

if __name__ == "__main__":
    main()
