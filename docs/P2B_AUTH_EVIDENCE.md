# P2b authorization evidence

Official source: https://github.com/Roblox/creator-docs/blob/main/content/en-us/cloud/auth/api-keys.md (Introspect API keys), checked 2026-12-18.

POST https://apis.roblox.com/api-keys/v1/introspect with JSON apiKey retrieves key metadata, not a resource creation. Response documents authorizedUserId, scopes with operations and resource selectors, enabled, expired and expirationTimeUtc. Expected authorized user: 12222313988. Verify enabled, not expired, exact intended scope and resource targets; authorizedUserId alone does not establish ownership of a future universe.

Proposed separate reviewed manual verification workflow: fixed HTTPS endpoint, no redirects or retries, secret only in request body, no raw response or exception logging, output only allowlisted verification results. No create endpoint. Do not execute until separately approved. Current provisioning workflow and entrypoint remain disabled.

Open: exact creation contract, endpoint-specific privacy, actual key introspection, scope interpretation, ownership and duplicate safeguards. No live key test performed.

## Scope policy
Official catalog https://create.roblox.com/docs/cloud/reference/scopes and introspection schema https://create.roblox.com/docs/cloud/auth/api-keys (checked 2026-12-18). Require exactly legacy-universe:manage, no additional operations or scope objects. This intentionally conservative policy may reject legitimate response variants. Scope is broad and does not prove creation authorization or private defaults. Live verification remains unapproved; no secret-enabled workflow exists.

## Hardening and live verification gate
The local policy requires an explicit future UTC expirationTimeUtc as well as enabled=true and expired=false. This is intentionally stricter than the observed documentation and may reject legitimate keys. The verifier establishes declared key identity, validity and scope only. Creation permission, least privilege and resource selectors remain unverified; no creation authorization is inferred. Responses over 65536 bytes are rejected; automatic proxies and redirects are disabled.

A proposed live workflow is stored as a non-executable template outside .github/workflows. Before activation, independently review the exact template, configure a dedicated environment with a restricted environment secret and approval controls, verify those controls are available on the repository plan, and obtain explicit owner approval. Do not copy the repository-level secret into logs or use it from an unreviewed branch. Activate only through a separately approved PR. Live execution requires a separate owner decision and exact reviewed main SHA. If environment protection is unavailable, stop and agree an alternative governance mechanism. No provisioning or deployment is authorized.
