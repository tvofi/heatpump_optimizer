## HPO Cloud Seat Dispatch: FIX-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites unless explicitly requested.
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fix-review.md` (review adversarially from a detached worktree at the pinned head SHA; verify code, tests, mutations, and harnesses independently).
- Never run `bus.sh` (local orchestrator only). Push your orphan verdict commit (`verdict.md` + `ev/`) to your assigned `refs/heads/probe/rev-*` ref (mandatory) and `refs/heads/review/<pr>` when fast-forward/permitted.

--- SEAT ---
HPO_SEAT_KEY: role=reviewer group=r12-pr4951-stack model=pro
- Role/Topic: `reviewer` / `r12-pr4951-stack`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4951`
- Target base/head SHA: `e4261c786f00a360a6ae8411ae711f7bcc11da11`
- Expected return ref(s): `refs/heads/probe/rev-4951-*`

---

### Assignment: Independent adversarial fix-review of `#4951` (stack on D2)

Fetch with `--no-tags`:
- Target head: `origin/handoff/r12-pr4951-stack` (`e4261c786f00a360a6ae8411ae711f7bcc11da11`)
- Base: `origin/main` (`b1664ef07e3fa44f15db86339a46a1a063e71bfd`)

Review from a **detached worktree** at `e4261c786f00a360a6ae8411ae711f7bcc11da11` per `dev/governance/roles/fix-review.md`.
1. Inspect the three-dot diff against base and verify code correctness, test soundness, and zero regressions.
2. Verify `tests/structure.py`, `tests/guard_pins.py`, `GATE_SCOPE=auto bash tests/run.sh`.
3. Publish orphan verdict commit (`verdict.md` + `ev/`) to `refs/heads/probe/rev-4951-<nonce8>` (and `refs/heads/review/4951` if permitted) and update `status/r12-post1500-rev-4951-stack.json`.
