## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push orphan commit containing lowercase `verdict.md` to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=R12-NZONE-PHYSICS model=pro
- Role/Topic: `design-reviewer` / `R12-NZONE-PHYSICS`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `bec77df6cb44d9af746b2c81748fa7a449d8167b`
- Expected return ref(s): `refs/heads/design-verdict/R12-NZONE-PHYSICS`

---

Round 2 adversarial design review for `R12-NZONE-PHYSICS` at pinned head `bec77df6cb44d9af746b2c81748fa7a449d8167b` (`refs/heads/design/R12-NZONE-PHYSICS`).

Compare the delta from Round 1 (`a9f6d19c91..bec77df6cb`) against Round 1 verdict `refs/heads/design-verdict/R12-NZONE-PHYSICS` (`f5876eadb9`) and verify every blocking point and `dr-1..dr-6` item is cleanly resolved in the tree without new regressions:
1. `is_direct_k` vs `emitter_kind` collision.
2. `actuation_slot` persistence + `FACTORY_KEPT` (and owner ruling `ADR-R12-032` keeping it hidden in Stage A UI forms).
3. `room_history.History` solar/wind/precip inputs.
4. Complete `two_zone_enabled` census against `origin/main` (`8178ae9f36`).
5. Schur-complement backward-Euler math and `[B, K, n]` derivative boundary / Stage-B readiness.

Return `Design review: approve bec77df6cb44d9af746b2c81748fa7a449d8167b` or `Design review: revise bec77df6cb44d9af746b2c81748fa7a449d8167b <class>` as an orphan commit containing lowercase `verdict.md` pushed to `refs/heads/design-verdict/R12-NZONE-PHYSICS`. Remember: do not include any host filesystem paths or private install values.
