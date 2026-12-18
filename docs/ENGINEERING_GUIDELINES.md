# Engineering guidelines

- Git-first; no durable runtime drift. Prefer small modular Luau scripts and strict typing.
- Server authoritative for rewards, purchases and state; validate and rate-limit client requests. Never trust client input.
- Pin tool and dependency versions before enabling build CI. Use deterministic formatting, lint and regression tests; measure performance.
- Track asset provenance, licensing, version/hash and import procedure. Never commit secrets, player data or unlicensed assets.
- Separate DEV and PROD credentials and data. Least privilege; PR CI read-only, no deployment secrets. Pin external actions to reviewed immutable SHAs.
- Build from clean checkout; record artifact hash and source SHA. Preserve previous known-good artifact and validate rollback.
- Evaluate player experience with human playtests; AI checks do not prove engagement.
- Prefer existing tooling; add infrastructure only for evidenced bottlenecks.
