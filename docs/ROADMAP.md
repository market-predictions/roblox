# Roadmap

- P0 Foundation: review this PR; structural CI passes; owner approval.
- P1 Build PoC: verify and pin Rojo/toolchain, build minimal place on clean runner, add lint and tests, retain artifact with SHA/hash.
- P2 Cloud provisioning: verify official API and create private DEV universe/place without Studio if supported; owner configures restricted secret. Never expose key in chat or Git.
- P3 Deploy and validate: owner approves DEV publish, verify runtime behavior, record version, repeat build and rollback. If cloud-only runtime validation fails, propose optional Studio rather than silently requiring it.
- P4 First game: define GDD, player experience and acceptance metrics; independent review and human playtest.
- P5 Extract reusable template after demonstrated reuse.
