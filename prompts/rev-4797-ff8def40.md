## HPO Cloud Seat Dispatch: FIX-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fix-review.md` (review adversarially from a detached worktree at the pinned head SHA; verify code, tests, mutations, and harnesses independently).
- Never run `bus.sh` (local orchestrator only). Push your orphan verdict commit (`VERDICT.md` + `evidence/`) to BOTH `refs/heads/probe/rev-<pr>-<nonce8>` AND `refs/heads/review/<pr>` (when fast-forward/permitted; probe ref is mandatory).

--- SEAT ---
HPO_SEAT_KEY: role=reviewer group=pr-4797 model=pro
- Role/Topic: `reviewer` / `pr-4797`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4797`
- Target base/head SHA: `ff8def4000`
- Expected return ref(s): `refs/heads/probe/rev-4797-*`

---

Independent fix-review of PR #4797 (audit: record Process Flow v11.0.0 shipped-defect RCA, head ff8def4000).
Follow dev/governance/roles/fix-review.md, defect-root-cause.md, and root-cause.md.
Verify all required RCA sections (named technical causes, process state, cost test with numbers, countermeasure links, no host paths or opinions).
Return VERDICT.md and evidence/ on your return ref.
