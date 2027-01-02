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
HPO_SEAT_KEY: role=reviewer group=rev-G-r13-nzone-bare-valves model=pro
- Role/Topic: `reviewer` / `rev-G-r13-nzone-bare-valves`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `ab2f7f9fb7d0`
- Expected return ref(s): `refs/heads/probe/agy-review-G-r13-nzone-bare-valves`

---

# Fresh Adversarial Review G45-G: r13-nzone-bare-valves at ab2f7f9fb7d0

- **Contract**: `dev/governance/roles/fix-review.md` at `origin/main`. Start from the code and the claim, NOT from the builder's account. Try to break it with cases of your own; run the finder's harness where there is one; break the new code by hand and see a check go red. What was never tried is named as not tried.
- **Target**: checkout detached at `ab2f7f9fb7d0`.
- **Verdict ref**: push `VERDICT.md` (first line `Fix review: merge ab2f7f9fb7d0` or `Fix review: request-changes ab2f7f9fb7d0`, then what was run with exit codes and count lines, every note with `Carry:` or `dismissed:`) + `logs/` (SHA first, exit code last) to `refs/heads/probe/agy-review-G-r13-nzone-bare-valves`. Author `hpo-fixer <70032254+tvofi@users.noreply.github.com>`. Post nothing on GitHub.
- **Focus**: R13-NZONE-BARE-VALVES (on R13-NZONE-ROOM-LAW 74b85c5292a3): unproven valves close at most half of the radiators; open-or-shut only from +5 C and 25% from +2 C, by the coldest hour of 7 days; below -5 C at most half of the rooms, the proven too; a short, stale or missing forecast counts as cold. Try to get past each limit by order of calls, restart, clock change, valve appearing/going, forecast ending early.
