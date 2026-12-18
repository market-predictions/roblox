# Architecture v0.1

Status: proposed. Goal: reproducible AI-assisted Roblox development without mandatory local Studio.

```mermaid
flowchart TD
  O[Product owner] --> I[GitHub issue]
  I --> A[Worker A]
  A --> P[Branch and PR]
  P --> C[CI and Rojo build]
  C --> B[Worker B assurance]
  B --> G[Owner approval]
  G --> M[Main and release tag]
  M --> D[Open Cloud deployment]
  D --> R[Private Roblox runtime]
  R --> I
  S[Optional Studio and MCP] -. runtime evidence .-> B
```

Git tracks code, requirements, configuration, tests and asset manifests. External assets require provenance, version or hash and reproducible import; mutable asset IDs alone are insufficient. Roblox owns live player data and analytics. Secrets belong in restricted secret storage. CI artifacts must identify source SHA. DEV and PROD use separate universes and credentials; PROD is out of scope. No custom orchestrator or database.

Unverified: initial universe creation without Studio, Open Cloud publishing permissions and asset coverage, cloud runtime testing and rollback. Do not treat successful build as runtime validation.
