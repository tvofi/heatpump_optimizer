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
HPO_SEAT_KEY: role=fixer group=r12-owner-class-ratchet-packet-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-owner-class-ratchet-packet-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-class-ratchet-packet-r2`, `refs/heads/handoff-body/r12-owner-class-ratchet-packet-r2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-class-ratchet-packet-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-owner-class-ratchet-packet-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-class-ratchet-packet-r2`, `refs/heads/handoff-body/r12-owner-class-ratchet-packet-r2`

---

# `R12-OWNER-CLASS-RATCHET-PACKET` R2 (Diagnose & Repair `prepr.sh rc=1` — Option B #2)

A prior cloud `prepr` run on `58336d48e50bbcee237e31bbe6cb0a37fd9217bc` (`origin/handoff/r12-owner-class-ratchet-packet`) exited `rc=1` without capturing the exact refusal line(s).

## Steps
1. Fetch target refs (`--no-tags`):
   `git fetch origin --no-tags refs/heads/handoff/r12-owner-class-ratchet-packet refs/heads/handoff-body/r12-owner-class-ratchet-packet`
2. Check out a clean branch at exact commit `58336d48e50bbcee237e31bbe6cb0a37fd9217bc` and extract `BODY.md` from `61634c3d31b5270247cbc9751d77d311dad921d7:BODY.md` to a private scratch path outside the repo.
3. Run `PREPR_SKIP_CLOSURES=1 PREPR_VERBOSE=1 bash tools/pr/prepr.sh <body-file>` to capture the exact failing step(s) and refusal line(s).
4. Fix ONLY the refused check(s) cleanly:
   - Never loosen a budget or delete working behavior.
   - Never register a grammar only in head's `tools/policy/agreement.mjs` (CI runs base's copy) — eliminate duplicate regex literals cleanly if `agreement` refuses.
   - Run `python3 tools/ci/selftest_scope.py record --step <step>` if `selftest_scope` reports `UNDER-SCOPED`.
5. Re-verify `--self-test` and mutation proof for any edited lines, commit cleanly on top of `58336d48e50bbcee237e31bbe6cb0a37fd9217bc`, and update `## Head` / `## Figures` / `## Red checks` in `BODY.md`.
6. Run synchronously: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` and verify `rc=0` and `refs/prepr-receipts/<new_sha>*` exists on `origin` (push the exact matched receipt ref if only written locally).
7. Push code to `refs/heads/handoff/r12-owner-class-ratchet-packet-r2` and `BODY.md` to `refs/heads/handoff-body/r12-owner-class-ratchet-packet-r2`. (If still failing after repair attempts, include the verbatim failure lines inside `BODY.md` under `## Pre-PR Failure`.)
