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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-assistant-guide-1a-70802c11 model=pro
- Role/Topic: `fixer` / `review-r12-owner-assistant-guide-1a-70802c11`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-assistant-guide-1a-70802c11`, `refs/heads/handoff-body/review-r12-owner-assistant-guide-1a-70802c11`

---

## Antigravity Cloud Migration Header
- Push to the exact return ref specified below (`refs/heads/probe/pre-owner-assistant-guide-1a-70802c11-local`), overriding any generic `fixer` ref.

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r12-owner-assistant-guide-1a-70802c11

Model: pro (opus-equivalent) because the verdict judges a change before it merges.
Decision: whether `R12-OWNER-ASSISTANT-GUIDE` part 1a (`setup_check` mechanical checks, translations, and config-flow changes) may merge.

You are the fix reviewer of `tvofi/heatpump_optimizer` under `dev/governance/roles/fix-review.md`; read it, `CLAUDE.md` and `dev/governance/rules/`. Call the owner `tvofi`. Post your comms INIT line first.

Review **`70802c113d32726e3641e9a1dd43fa542d0e7a16`** (`refs/heads/handoff/r12-owner-assistant-guide-1a`; body `BODY.md` on `refs/heads/handoff-wip/r12-owner-assistant-guide-1a-body` `8a760711ca15`; rendered previews on `refs/heads/handoff-wip/r12-owner-assistant-guide-1a-previews` `eb9be197a116`). Check the diff from merge base `d802c2075ef75e6b29db94c840bf29dded2b6eac...70802c113d32726e3641e9a1dd43fa542d0e7a16` (56 files, +2975/-393), and verify the 8 removed stale `tests/mutation_ledger/` files.

Specific checks owed:
1. Run `PYTHONPATH=tests/hastub python3 tests/setup_check.py`, `PYTHONPATH=tests/hastub python3 tests/setup_check.py --full`, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, and `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow`. Check mutation proofs reported in `BODY.md` (including the `_stops` NaN duty-dropout guard and `config_flow.py:2919`).
2. Verify each of the 4 findings + 2 inbox notes in `BODY.md`:
   - Finding 3 (`shared_tank()` / `params.combi_tank_active` reading vs `combi_store` coordination).
   - Finding 4 (`too_few_hours_since_change` when `e.tank_new` is true across all 6 languages; note the recorded-install frequency caveat owed locally before release — do not block solely on absence of private recorded installs, do record whether a Carry/release note is owed).
   - Inbox note 1 (`same_water` comparing `loop_return` and `pump_return` while heating when two waters and one circuit are proven).
   - Inbox note 2 (`outlet_limit` flagging repeated DHW charges ending below standing set-point at the same highest supply temperature, plus `_stops` NaN duty-dropout guard).
3. Inspect the 96 rendered previews on `refs/heads/handoff-wip/r12-owner-assistant-guide-1a-previews` (`eb9be197a116`) for overflow/clipping/missing translation keys across all 6 languages (`da`, `de`, `en`, `fi`, `nb`, `sv`), light/dark, desktop/mobile.
4. Check `tests/structure.py` and architecture score (`tools/audit/archscore/`) before vs after; check no unexpected budget raises or `CODEOWNERS` policy drift.
5. Verify claim file (`tests/golden/claimed_drift.txt`) only claims `config_flow.json` and that `origin/main` has no unaddressed conflict or regression.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (`check_scopes.py --population`, `enumerate.py d12-cells --pairs`, `tests/generality_matrix.py`), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

OWNER RULING, 25 December (`R12-OWNER-ASSISTANT-GUIDE`, binding): "the general rule from now on should be that the AI should only do things no reasonably simple mechanical check can do." Verify every check added here is mechanical, simple, general (no special-case branching for a test row), and does not leave AI logic doing what a simple mechanical check can do.

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

Publish `verdict.md` (first line `Fix review: merge 70802c113d32726e3641e9a1dd43fa542d0e7a16` or `Fix review: blocked 70802c113d32726e3641e9a1dd43fa542d0e7a16 <class>: <why>`, then `pending-ci: gate`), each finding with a `Carry:` line, and `ev/HEAD.txt` holding `70802c113d32726e3641e9a1dd43fa542d0e7a16` to `refs/heads/probe/pre-owner-assistant-guide-1a-70802c11-local`. No pull request, no other push. No home paths or account names. Then end.

LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.

A review's evidence: exactly one file, `ev/HEAD.txt`, holding the full head SHA its verdict names; no other `ev/` file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line `Carry: <group>`, `Carry: #<issue>` or `Carry: dismissed: <reason of two words or more>` (`Carry: none` is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-owner-assistant-guide-1a-70802c11`
