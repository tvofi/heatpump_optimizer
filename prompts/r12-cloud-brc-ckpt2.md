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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-ckpt2 model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-ckpt2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-ckpt2`

---

Finish Batch R + Combi Checkpoint 2 on clean Linux cloud hardware starting strictly from `refs/heads/handoff-wip/r12-brc-ckpt2` (`f24cf262ab6f829b5e3bc269699020f3df1e315d`).

## Hard Constraints (NEVER violate)
- **NEVER rewrite Checkpoint 1 (`..22fe976d3a84ef1de4d20fa3fb600c302f7b2acc`) or existing Checkpoint 2 commits (`..f24cf262ab6f829b5e3bc269699020f3df1e315d`)!** Add strictly NEW commits on top of `f24cf262ab6f829b5e3bc269699020f3df1e315d`.
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>` on every commit.
- **NO `getattr(..., default)` in production code** (`pump_arbiter.py` must read plain `inp.params.combi_heat_stop_c`; repair test stand-ins only!).
- **NO budget raises** in `tests/structure_budgets.json` (and do NOT touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `tests/golden/claimed_drift.txt` unless fixing a real regression).
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-ckpt2`** (do NOT push `handoff-body/*`, `handoff/r12-brc-engine-fixes`, `probe/*`, `review/*`, or PR branches — the local orchestrator verifies and promotes via `hpo-author`!).

## Exact Work to Complete
1. Fetch `--no-tags origin refs/heads/handoff-wip/r12-brc-ckpt2` and `a5b4956115a9a399e00bf0a157b2f22779569653`; checkout `f24cf262ab6f829b5e3bc269699020f3df1e315d`.
2. **Fix remaining test stand-ins & engine review findings**:
   - Claude Code's engine review on `22fe976d3a` found: `guard_pins.py` stopped at line 512 and `features_surface.py` stopped because `_combi_heat_stop_c` (`pump_arbiter.py:813`) read an attribute test stand-ins lacked; behind it `2 of 1094` pins in `guard_pins.py` and `1 of 1186` in `features_model.py` failed.
   - Commit `f24cf262ab` already started repairing 11 stand-ins + `_ABSENT_IS_NOT_DEFAULT`. Run WHOLE (unpiped):
     - `python3 tests/guard_pins.py`
     - `python3 tests/features_surface.py`
     - `python3 tests/features_model.py`
     - `python3 tests/config_flow_steps.py`
     - `python3 tests/features_dhw.py`
     - `python3 tests/doc_claims.py`
   - Fix EVERY failure cleanly (stand-in fixes in tests, real bugs in product if any, ZERO `getattr` default in product). Re-run each script WHOLE until `rc=0`.
3. **Clear `tests/structure.py` (`module_excess_loc 16714 > 16700`, +14 over cap)**:
   - Run `python3 tests/structure.py`. Trim >= 15 lines cleanly in `valve_store.py` / `thermal_model.py` (or whichever touched module grew — tighten verbose helper/doc bloat without deleting any functionality or raising any budget!) until `python3 tests/structure.py` exits `rc=0` (`STRUCTURE RATCHET PASSED`) and `python3 tools/policy/budget_raise_gate.py --base a5b4956115a9a399e00bf0a157b2f22779569653 --head HEAD --pr 0` exits `rc=0`.
4. **Mutation table zero unpinned & zero stale**:
   - Run `python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed` (pinning killed changed-line mutants into `tests/mutation_ledger/killed_by/`), add fast killing pins in `tests/guard_pins.py` for any real survivor, remove any stale ledger entries, and verify `python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --max 0` exits `rc=0`!
5. **Final verification suite at committed HEAD (record exact unpiped `rc` + verbatim last line of EVERY script run, and explicitly list every relevant script NOT run)**:
   - `python3 tests/guard_pins.py`
   - `python3 tests/features_surface.py`
   - `python3 tests/features_model.py`
   - `python3 tests/config_flow_steps.py`
   - `python3 tests/features_dhw.py`
   - `python3 tests/doc_claims.py`
   - `python3 tests/structure.py`
   - `python3 tools/policy/budget_raise_gate.py --base a5b4956115a9a399e00bf0a157b2f22779569653 --head HEAD --pr 0`
   - `python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --max 0`
   - `python3 tests/comment_ratchet.py`
   - `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
   - `python3 tests/generality_matrix.py`
   - `python3 tests/plan_view.py`
   - `node tests/card.mjs` and `node tests/card_drift.mjs a5b4956115a9a399e00bf0a157b2f22779569653`
   - If `mypy` is installed, run `python3 tests/typing_ruler.py --mypy` (else explicitly list it under NOT RUN).
6. Put the exact verification ledger (every script run with unpiped `rc` + verbatim last line, plus every script NOT run) in the final commit message body and in your queue status note, push to `refs/heads/handoff-wip/r12-cloud-brc-ckpt2`, and stop cleanly.
