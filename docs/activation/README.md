# DEV activation preparation (issue 5)

Status: blocked. These files are offline review inputs. No workflow, permission,
secret or repository setting is changed. Do not run a creation request as a probe.

## Contract evidence

[Roblox scope catalog](https://create.roblox.com/docs/cloud/reference/scopes.md)
lists POST /universes/v1/universes/create under universe:write, not
legacy-universe:manage. The verifier expects one universe scope with only the write operation.
Legacy, mixed and targeted records fail closed. The fixture is synthetic.
A metadata match alone proves neither unrestricted access nor creation rights.
[Roblox OpenAPI](https://create.roblox.com/docs/cloud/openapi.json) identifies
Places_CreateUniverse, API key support, the optional groupId query and the
request and response schemas. A reviewer can independently run
python3 docs/activation/check_spec.py PATH_TO_DOWNLOADED_OPENAPI_JSON
offline. This verifies the structural subset used by the candidate, not any key.

Before activation, obtain evidence that the owner's key can target creation
before a universe exists. A grant on an existing universe is insufficient
evidence. Require separate approval for any live introspection. Never broaden
a key automatically. If this grant cannot be established, stop.

## Repository protection

Review attempt-tag.json as a proposed GitHub repository ruleset payload.
Do not apply during review. Before activation verify the effective rules on
the exact tag, including inherited rules, no bypass and no update or deletion.
Allow initial creation only through the approved path. An existing tag,
missing evidence or any ambiguous state blocks launch. Never delete or reset it.

## Proposed workflow for a separate implementation PR

1. Manual dispatch only on protected main, run attempt 1, fixed concurrency
   group for this owner and DEV, cancel-in-progress false. Require owner
   approval for one empty Baseplate on the reviewed main SHA. Reject any
   mismatch with the event SHA, current main or approved SHA. No PR triggers.
2. With read-only access confirm all four main checks, effective rules,
   account 12222313988, no existing DEV, and independent approval of the
   workflow. Require protected environment approval and verified minimum
   scope before reserving. Stop on unknowns.
3. Isolate the GitHub writer from Roblox secrets. Reserve the exact fixed
   tag once using reserve_github. No checkout credentials persisted. Only
   a fresh 201 matching ref and SHA may allow this run to advance.
4. A separate protected job must refuse reruns, stale approvals and outputs
   from other runs. Expose the Roblox secret only to its creation step.
   The current main(create_ref=...) expects an in-process callback. Review a
   one-use handoff before splitting jobs. Never substitute a constant True.
5. Send one POST with templatePlaceId 95206881, isPublish false, no groupId.
   Require HTTP 200 and both positive int64 IDs. Never retry. Retain the tag
   even on cancellation or timeout. Reconcile manually in Creator Hub.
6. Verify owner, universe, root place and private status. Upload and deployment
   remain separately blocked. Activation requires a new independent review
   and explicit owner authorization.

## Can creation precede the first DEV universe?

The [official target rules](https://create.roblox.com/docs/cloud/reference/scopes)
allow a user-owned API key to omit the top-level universe selection. This is
broad access across personal experiences and permitted group experiences.
The [scope list](https://create.roblox.com/docs/cloud/reference/scopes.md)
maps creation to universe:write. The reviewed operation declares an empty
targetResourceSpecifier, not a required existing universe ID.

This supports a documented bootstrap path, not proof of an effective grant.
Do not infer an unrestricted grant from missing introspection fields.
The previously observed legacy-universe:manage grant is insufficient evidence.
Do not expand the existing key or create another key as part of this PR.

First inspect Creator Hub permission labels and target options without saving
changes. Record only scope, owner and target class. Never record the key.
If broad access is the only option, require explicit acceptance of its reach
and a short-lived isolated credential with revocation after the attempt.
If the UI requires an existing target or the scope is unavailable, stop.
