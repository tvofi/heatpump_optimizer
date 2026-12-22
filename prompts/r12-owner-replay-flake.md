## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-replay-flake model=pro
- Role/Topic: `fixer` / `r12-owner-replay-flake`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-replay-flake`, `refs/heads/handoff-body/r12-owner-replay-flake`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-replay-flake model=pro
- Role/Topic: `fixer` / `r12-owner-replay-flake`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-replay-flake`, `refs/heads/handoff-body/r12-owner-replay-flake`

---

# `R12-OWNER-REPLAY-FLAKE` (`B5.2b`)

Diagnose and fix the recurring failure/flake rate in `tests / replay` (measured at ~29.6% failure across 793 historical runs) starting from latest `origin/main` (`git fetch origin --no-tags main`).

## Steps
1. Inspect `tests/replay.py`, its fixtures, workflow invocation in `.github/workflows/tests.yml` (read-only — do NOT edit `.github/workflows/` in this PR so you stay conflict-free with `r12-owner-ci-fastpath`), and any replay helper modules or golden/threshold tolerances.
2. Reproduce the root cause(s) of flakiness or brittle staleness with a failing test / null control first (e.g., clock/wall-time sensitivity, host CPU contention, unordered dict/set iteration, non-deterministic solver tie-breaking, or stale fixture expectations).
3. Fix the root cause cleanly without loosening real regression assertions or masking genuine product bugs. If a genuine production bug causes a replay failure, fix it minimally only if directly inside replay's contract or document clearly with a carry.
4. Prove the fix with:
   - Before/after repro + null control (confirm an injected genuine regression still fails replay).
   - Mutation proof on added/modified assertions or logic.
   - `GATE_SCOPE=auto` (never full unscoped `tests/run.sh` or `tests/stress.py`) + targeted replay fixture subset runs.

## Constraints
- Do NOT edit `.github/workflows/*`, `tests/entities.py` workflow pins, Option B files (`tools/audit/classes/`, `review_packet.py`, `ci_predict.py`, `bus.sh`, `loop_ledger.py`), `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Push code to `refs/heads/handoff/r12-owner-replay-flake` and `BODY.md` (with all required headings) to `refs/heads/handoff-body/r12-owner-replay-flake`.
