# Development flow

1. G0: issue defines scope, acceptance criteria and risk; clarify blockers.
2. Worker A creates branch, implements code/assets/tests, opens PR.
3. G1/G2: deterministic build, lint and tests; record exact SHA and outputs. Foundation CI is structural only; build/lint/test gates remain pending.
4. G3: private runtime validation against acceptance criteria; record evidence and environment. Studio optional; missing runtime evidence blocks gameplay acceptance.
5. G4: independent Worker B reviews exact SHA, records PASS or findings. Changed SHA requires renewed review of affected scope.
6. G5: owner explicitly approves merge; no agent self-merge. Failed gates return to relevant step.
7. G6: separately approved release, immutable artifact and target IDs, publish to DEV, smoke test; record version and rollback candidate. PROD requires separate approval.

Definition of done: scoped acceptance criteria met, Git reproducible, applicable gates evidenced, no critical/high findings, documentation updated, owner approval recorded. Foundation changes do not require gameplay tests but must explicitly mark them not applicable.
