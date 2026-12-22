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
HPO_SEAT_KEY: role=fixer group=r12-instr-owed-lines-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-instr-owed-lines-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-owed-lines-r2`, `refs/heads/handoff-body/r12-instr-owed-lines-r2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-instr-owed-lines-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-instr-owed-lines-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-owed-lines-r2`, `refs/heads/handoff-body/r12-instr-owed-lines-r2`

---

# `R12-INSTR-OWED-LINES` R2 (1-Command `selftest_scope` Repair — Unlocks Option B #3)

On exact handoff commit `8d3c9d573d0c30c988ded367e06b1ce03e594645` (`origin/handoff/r12-instr-owed-lines`), `prepr.sh` passed every check except ONE refusal in `ci predict`:

```
PREDICT governance / instrument-self-tests SELFTEST SCOPE UNDER-SCOPED step post-merge-bookkeeping:
  files misses ['tools/audit/seat/head_ready.py', 'tools/policy/fixtures/required-contexts.json']
  -- `python3 tools/ci/selftest_scope.py record --step post-merge-bookkeeping` adds what the step reads now
```

## Steps
1. Fetch target refs (`--no-tags`):
   `git fetch origin --no-tags refs/heads/handoff/r12-instr-owed-lines refs/heads/handoff-body/r12-instr-owed-lines`
2. Check out a clean branch at exact commit `8d3c9d573d0c30c988ded367e06b1ce03e594645` and extract `BODY.md` from `6fd9373e2a6433957e9016e83d67ebbd25adfa85:BODY.md` to a private scratch path outside the repo.
3. Run: `python3 tools/ci/selftest_scope.py record --step post-merge-bookkeeping`
4. Inspect `git diff` (verify only the `post-merge-bookkeeping` recorded scope entries were updated cleanly), commit on top of `8d3c9d573d0c30c988ded367e06b1ce03e594645` with a clear commit message.
5. Update `## Head` / `## Figures` / `## Red checks` in `BODY.md` to the new head SHA.
6. Run synchronously: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` and verify `rc=0` and `refs/prepr-receipts/<new_sha>*` exists on `origin` (push the exact matched receipt ref if only local).
7. Push code to `refs/heads/handoff/r12-instr-owed-lines-r2` and updated `BODY.md` to `refs/heads/handoff-body/r12-instr-owed-lines-r2`.
