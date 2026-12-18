# P2b authorization evidence

Official source: https://github.com/Roblox/creator-docs/blob/main/content/en-us/cloud/auth/api-keys.md (Introspect API keys), checked 2026-12-18.

POST https://apis.roblox.com/api-keys/v1/introspect with JSON apiKey retrieves key metadata, not a resource creation. Response documents authorizedUserId, scopes with operations and resource selectors, enabled, expired and expirationTimeUtc. Expected authorized user: 12222313988. Verify enabled, not expired, exact intended scope and resource targets; authorizedUserId alone does not establish ownership of a future universe.

Proposed separate reviewed manual verification workflow: fixed HTTPS endpoint, no redirects or retries, secret only in request body, no raw response or exception logging, output only allowlisted verification results. No create endpoint. Do not execute until separately approved. Current provisioning workflow and entrypoint remain disabled.

Open: exact creation contract, endpoint-specific privacy, actual key introspection, scope interpretation, ownership and duplicate safeguards. No live key test performed.
