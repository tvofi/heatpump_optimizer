## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=review-r12-owner-release-speed-30d0087e model=pro
- Role/Topic: `fixer` / `review-r12-owner-release-speed-30d0087e`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-release-speed-30d0087e`, `refs/heads/handoff-body/review-r12-owner-release-speed-30d0087e`

---

## Antigravity Cloud Migration Header
- Push to the exact return ref specified below (`refs/heads/probe/pre-owner-release-speed-30d0087e-local`), overriding any generic `fixer` ref.

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r12-owner-release-speed-30d0087e

Model: pro (opus-equivalent) because the verdict judges a change before it merges.
Decision: whether `R12-OWNER-RELEASE-SPEED` (`tools/replay/release_speed.py`) may merge.

You are the fix reviewer of `tvofi/heatpump_optimizer` under `dev/governance/roles/fix-review.md`; read it, `CLAUDE.md`, and `dev/governance/rules/`. Call the owner `tvofi`. Post your comms INIT line first.

Review **`30d0087e96687ff166195f9469247dd4269b5ce1`** (`refs/heads/handoff/r12-owner-release-speed`; body `BODY.md` on `refs/heads/handoff-body/r12-owner-release-speed` `5c1f6c203d`). Diff vs `origin/main` is 5 files, +485 lines:
- `.github/workflows/governance.yml`
- `tests/closures.json`
- `tests/entities.py`
- `tools/ci/selftest_closures.json`
- `tools/replay/release_speed.py`

Specific checks owed:
1. Run `python3 -I tools/replay/release_speed.py --self-test` and verify all assertions pass (`13 passed, 0 failed` claimed in `BODY.md`).
2. Verify planted 1.5x vs unplanted 1.0x null control on `tests/replay/synthetic-dhw-only.json`:
   - `python3 -I tools/replay/release_speed.py HEAD HEAD --fixture tests/replay/synthetic-dhw-only.json --plant 1.5` (expect rc 1, RED)
   - `python3 -I tools/replay/release_speed.py HEAD HEAD --fixture tests/replay/synthetic-dhw-only.json --plant 1.0` (expect rc 0, green)
3. Inspect `perturb_fixture` and `judge` math in `tools/replay/release_speed.py`: verify per-round perturbation (`1 +/- step * 1e-10`), `ref_ms` normalization, widest-null bounds (`max`), bidirectional `evals_null`, median aggregation, exit code 2 on measurement failure, and `nfev + njev` / false-RED probability caveat. Verify mutation proofs claimed in `BODY.md` (at least spot-check key `judge` mutants).
4. Run `python3 tools/ci/selftest_scope.py static`, `python3 tools/ci/selftest_scope.py precheck --base 959b258ff49d`, `python3 tests/structure.py`, and `env -u PYTHONDONTWRITEBYTECODE python3 tests/entities.py` (or check `tests/closures.json` & `.github/workflows/governance.yml` wiring cleanly).
5. Check simplicity, no special cases, no `VERSION` / `manifest.json` / `RELEASE_NOTES.md` / budget raises, and run `python3 -I tools/audit/seat/ref_privacy.py` on the diff.

Publish `verdict.md` (first line `Fix review: merge 30d0087e96687ff166195f9469247dd4269b5ce1` or `Fix review: blocked 30d0087e96687ff166195f9469247dd4269b5ce1 <class>: <why>`, then `pending-ci: gate`), each finding with a `Carry:` line, and `ev/HEAD.txt` holding `30d0087e96687ff166195f9469247dd4269b5ce1` to `refs/heads/probe/pre-owner-release-speed-30d0087e-local`. No pull request, no other push. No home paths or account names. Then end.

LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.

A review's evidence: exactly one file, `ev/HEAD.txt`, holding the full head SHA its verdict names; no other `ev/` file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line `Carry: <group>`, `Carry: #<issue>` or `Carry: dismissed: <reason of two words or more>` (`Carry: none` is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-owner-release-speed-30d0087e`
