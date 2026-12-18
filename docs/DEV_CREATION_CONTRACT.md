# DEV creation candidate — issue 5

Inactive. No workflow supplies a reservation callback. CLI invocation cannot create resources.

The [Roblox OpenAPI document](https://create.roblox.com/docs/cloud/openapi.json)
operation Places_CreateUniverse lists API key support and universe:write in
x-roblox-scopes. OAuth explicitly names that scope. The API key security entry
does not establish equivalence with legacy-universe:manage. Verify effective
creation rights and caller identity before activation.

CreateUniverseOperationRequest uses templatePlaceId (int64) and optional
isPublish (false here). Omit groupId for caller ownership. HTTP 200
CreateUniverseOperationResponse contains universeId and rootPlaceId (int64).
Never infer privacy or ownership from these fields.

Before any approved run, check for existing DEV resources and protect the fixed
attempt tag against updates and deletion. Bind the reviewed main SHA and a
dedicated GitHub token to reserve_github in a separately reviewed activation.
Only a fresh 201 matching the fixed tag and commit permits one POST.
Never clear the tag. On uncertainty reconcile manually in Creator Hub.
No upload until ownership, private status and separate authorization are confirmed.
