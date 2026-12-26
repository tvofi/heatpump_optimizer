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
HPO_SEAT_KEY: role=fixer group=fix-r12-owner-circulation-planning-r2 model=pro
- Role/Topic: `fixer` / `fix-r12-owner-circulation-planning-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix-r12-owner-circulation-planning-r2`, `refs/heads/handoff-body/fix-r12-owner-circulation-planning-r2`

---

## Antigravity Cloud Migration Header
- Push code to `refs/heads/handoff/r12-owner-circulation-planning` and updated `BODY.md` to `refs/heads/handoff-wip/r12-owner-circulation-planning-body`.

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-circulation-planning-r2

Decision: repair both blocking findings and body notes from review `b226d45d` (`origin/probe/pre-owner-circulation-planning-64c2335a-local:verdict.md`) on `R12-OWNER-CIRCULATION-PLANNING`.

You are the fixer of `tvofi/heatpump_optimizer` under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md`, and `dev/governance/rules/`. Call the owner `tvofi`. Post your comms INIT line first.

Start from **`64c2335a965ddf3f7ac73ce2fd30f091b376f147`** (`refs/heads/handoff/r12-owner-circulation-planning`). First fetch and read in full:
`git fetch -q origin main refs/heads/probe/pre-owner-circulation-planning-64c2335a-local:refs/remotes/origin/probe/pre-owner-circulation-planning-64c2335a-local && git show origin/probe/pre-owner-circulation-planning-64c2335a-local:verdict.md`
Also read the existing `BODY.md` on `refs/heads/handoff-wip/r12-owner-circulation-planning-body`.

Fix BOTH blocking findings and all body notes:

1. **Merge conflict against `origin/main` (`0bba755927` or current tip):**
   - Merge `origin/main` in (never rebase / force-lose history), resolving conflicts cleanly in `circulation.py`, `off_restore.py`, `tests/features_actuation.py`, and the triage JSON, preserving both sides' intent.
   - Verify `git merge-tree --write-tree origin/main HEAD` exits 0 with no conflicts.

2. **`off_restore.async_let_go` closing before `EVENT_HOMEASSISTANT_STOP` breaks `circulation.async_stop`:**
   - Write a failing-first test demonstrating `off_restore.async_let_go` closing before `EVENT_HOMEASSISTANT_STOP` breaks `circulation.async_stop`.
   - Fix the ordering/lifecycle cleanly (simple and general, no special-case patch).
   - Prove the fix with mutation testing (`tools/audit/seat/mutant_run.py`) showing the test turns red when the fix is reverted.

3. **Body notes (4th review round per `fix-review.md`):**
   - Add a `## Re-cut` section to `BODY.md`.
   - Reconcile `BODY.md` figures: fix `676` vs `647` mismatch to match `<details>` and `REFUSAL`.
   - Update `## Mutation proof` and `## Architecture score` to compare against `b9759189` (and record `class_excess_loc` accurately vs `b9759189` and batch D).
   - Address or document the `r12_circulation_tank_stop.py` harness note (`stopper.holds(...)` when `space_pump_should_run` is `False`, hardcoded DHW draw note).

Do not touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `tests/structure_budgets.json` (raise). Run `python3 -I tools/audit/seat/ref_privacy.py` on your diff before pushing. Run scoped tests (`tests/features_actuation.py`, `tests/structure.py`, etc.).

Push the repaired commit to `refs/heads/handoff/r12-owner-circulation-planning` and updated `BODY.md` (with `## Head` matching the pushed commit SHA) to `refs/heads/handoff-wip/r12-owner-circulation-planning-body`.

LAST STEP (binding): after your return refs are pushed and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.

Comms topic `fix-r12-owner-circulation-planning-r2`
