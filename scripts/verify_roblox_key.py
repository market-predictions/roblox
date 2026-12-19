"""Read-only key metadata verification; no creation or deployment."""
from datetime import datetime, timezone
import json
import os
import urllib.request
import urllib.error

URL = "https://apis.roblox.com/api-keys/v1/introspect"
EXPECTED_USER = 12222313988

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def assess_expiration(data):
    # Conservative local policy: require an explicit future UTC expiry.
    # Creator Hub and Open Cloud release announcement use different names.
    fields = [data[k] for k in ('expirationTimeUtc', 'expirationUtcTime') if k in data]
    if not fields or any(value != fields[0] for value in fields):
        return False
    value = fields[0]
    if not isinstance(value, str):
        return False
    try:
        expiry = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return expiry.utcoffset() is not None and expiry.utcoffset().total_seconds() == 0 and expiry > datetime.now(timezone.utc)
    except (ValueError, OverflowError):
        return False

def identity_checks(data):
    if not isinstance(data, dict):
        return {"response_object": False}
    user = data.get("authorizedUserId")
    return {
        "authorized_user": (type(user) is int and user == EXPECTED_USER)
                           or (type(user) is str and user == str(EXPECTED_USER)),
        "enabled": data.get("enabled") is True,
        "not_expired": data.get("expired") is False,
        "future_expiration": assess_expiration(data),
    }

def assess(data):
    return all(identity_checks(data).values())

def assess_scope(data):
    # Accept only the expected metadata shape. Effective access remains unproven.
    scopes = data.get("scopes") if isinstance(data, dict) else None
    return (isinstance(scopes, list) and len(scopes) == 1
            and scopes[0] == {"name": "universe", "operations": ["write"]})

def scope_diagnostics(data):
    """Fixed labels only: never emit response values or arbitrary field names."""
    scopes = data.get("scopes") if isinstance(data, dict) else None
    if not isinstance(scopes, list):
        return "scopes_not_list"
    labels = ["count_empty" if not scopes else "count_one" if len(scopes) == 1 else "count_multiple"]
    for entry in scopes[:8]:
        if not isinstance(entry, dict):
            labels.append("entry_not_object")
            continue
        name = entry.get("name")
        ops = entry.get("operations")
        labels.append("name_universe" if name == "universe" else "name_legacy" if name == "legacy-universe" else "name_other")
        labels.append("ops_write" if ops == ["write"] else "ops_qualified_write" if ops == ["universe:write"] else "ops_empty" if ops == [] else "ops_other")
        labels.append("extra_fields" if set(entry) - {"name", "operations"} else "no_extra_fields")
        for field in ("universeIds", "targetResourceSpecifier", "resourceIds", "targetResourceSpecifiers"):
            if field in entry:
                value = entry[field]
                labels.append(field + ("_empty" if value in (None, "", [], {}) else "_present"))
    return ", ".join(labels)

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
                raise SystemExit('Introspection failed: response too large; no response details logged')
            data = json.loads(raw)
        passed = assess(data)
    except urllib.error.HTTPError as error:
        code = error.code
        category = str(code) if type(code) is int and 300 <= code <= 599 else "other"
        raise SystemExit(f"Introspection failed: HTTP {category}; no response details logged") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise SystemExit("Introspection failed: transport; no response details logged") from None
    except (json.JSONDecodeError, UnicodeError):
        raise SystemExit("Introspection failed: invalid JSON; no response details logged") from None
    except Exception:
        raise SystemExit("Introspection failed: unexpected error; no response details logged") from None
    if not passed:
        failed = ", ".join(name for name, ok in identity_checks(data).items() if not ok)
        raise SystemExit("Identity or validity not verified: " + failed)
    if not assess_scope(data):
        raise SystemExit("Expected exclusive universe:write scope not verified: " + scope_diagnostics(data))
    print("Expected authorized user, key validity and exclusive universe:write scope verified; creation authorization not proven")

if __name__ == "__main__":
    main()
