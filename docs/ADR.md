# Architecture decisions (proposed)

| ID | Decision | Rationale / tradeoff |
|---|---|---|
| 001 | Git design authority | Reproducible; external assets need manifests |
| 002 | Cloud-first, Studio optional | Less local dependency; runtime testing unresolved |
| 003 | Rojo build integration | Standard filesystem mapping; asset coverage must be tested |
| 004 | Two logical agent roles | Independent review without extra orchestration |
| 005 | GitHub Actions for CI | Deterministic checks; no deploy from PR |
| 006 | Open Cloud for DEV publishing | Controlled API; initial provisioning unverified |
| 007 | One repo initially | Extract reusable factory only after evidence |
| 008 | Explicit owner merge/release approval | Prevent unintended changes; human gate |
| 009 | Instant default | Escalation requires explicit permission |
