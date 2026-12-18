# Agent operating contract

- Read README and docs before work; Git is design authority, not chat or Studio.
- Worker A implements scoped issues on branches, records acceptance criteria, tests and evidence. Worker B independently reviews the exact candidate SHA; no self-approval.
- Never merge or publish without explicit owner approval. Do not bypass checks or change scope silently.
- Use Instant by default; obtain explicit approval before higher reasoning, model or credit-consuming environment. Prefer deterministic tools; never invent test results or costs.
- Keep secrets out of Git, logs and chat. Repository is public. No production credentials in PR workflows.
- Report blockers, untested assumptions, changed files, commit SHA and evidence. Persist durable decisions in Git.
- Studio/MCP optional for sandbox inspection; export durable changes to Git and rebuild before acceptance.
