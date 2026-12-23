Round 12 group `R12-HARN-D15-INPUTS`: what a D15 seat needs to reproduce `unsolved_publish` (D15 step 8) and to be handed more than one bundle.

- **The cold-restart arm.** `tests/replay.py`'s `run_fixture` reads `controls.cold_restarts`, a list of ISO instants. At each it builds the coordinator with no unload handover, so setup's first refresh reads the inputs and publishes the not-run payload; the row is returned under `cold_restarts`. `controls.reloads` hands the last publish over, so it cannot show this.
- **It is visible where the seat looks.** `tools/replay/debug_replay.py` prints one `RESULT cold_restart=` line per restart. Before, its command line said nothing of the arm.
- **Order within a cycle.** A cold restart runs after the cycle's readings are set, so its first refresh reads them. Away commands and reloads stay where they were: an earlier head of this branch moved them too, which changed `install-away.json`'s recorded away plan (space heat at the reload 10.46 -> 11.0 kWh) and was undone.
- **Naming a bundle.** `dev/governance/dimensions/D15.md` has each bundle named in the task as `LABEL=PATH`, the label being the one `enumerate.py d15-installs` prints.

**What a seat must do differently** (policy): a D15 seat takes its bundles as `LABEL=PATH`, and reproduces `unsolved_publish` by putting `controls.cold_restarts` in the replay half it replays. The other D15 edits shorten sentences to stay under the file's caps.

The second bundle itself is not here: it stays on the owner's host with D15's local seats. This diff carries only the arm and how a seat names a bundle. `debug_replay.py` is not in the roster entry's `files`; it is added because the brief asks that the anomaly reproduce through it.

## Head

69d561b4f4270b7181dc5a446749ea82dfa682ca

Measured 2026-12-23. Base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7, this branch's merge base; `origin/main` was 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0 and merges without a conflict.

## Mutation proof

By hand in a clone, since `mutant_run.py` draws nothing outside `custom_components/` here. Both unmodified controls exit 0; each mutant exits 1:

- M1, the restart is handed `coord.data`: `control:cold_restart:after_solved_cycle_publishes_not_run`.
- M2, `skip_first_solve=False`; M3, the row is not recorded; M4, the readings are cleared before the restart: that check and `control:cold_restart:at_cycle_zero_publishes_not_run`.
- M5, `debug_replay.py` prints no line; M6, it prints only the first: `debug replay: a cold restart in the replay half survives the window's trim, and each one replayed prints one line`.

## Null control

- The same one-hour window with `controls.reloads` in place of `controls.cold_restarts`: `debug_replay.py` prints no `cold_restart` line, and `control:cold_restart:null_reload_records_none` holds.
- The cold-restart window at the base: `debug_replay.py` exits 0 and prints no `cold_restart` line, so the control was ignored.

## Figures

- `PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --fixture <F> --start 2026-01-15T01:00:00+00:00 --end 2026-01-15T02:00:00+00:00 --step-minutes 30`, `<F>` being `tests/replay/synthetic-dhw-only.json` with one cold restart at 01:30Z: at the base no line; at the head one, with `"optimization_status": "not_run"`, `"solve_time_ms": 0`, `"action_mode": null`, `"inputs_read": true`. `finite`, `unit`, `no_default`, `agreement` and `cycle` are 0 at both.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/replay.py --one <copy of tests/replay/install-away.json>`, the only fixture with a reload, its window cut to 15:45Z to 16:15Z in a copy and `--step-minutes 15`: two cycles, no offender at either end; `results` and `away` (the reload with its away command, and the plan each cycle gave) are equal at the base and the head.
- `replay.controls()`, `replay.synthetic_reproduces()` and the three replay tools' `gate_checks()`: 89 checks, 0 failed at the head; 91, 0 failed on the head merged with `origin/main`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 5 script(s) run, 39 scoped out.` Those five, with `PYTHONPATH=tests/hastub`:
  - `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
  - `python3 tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`
  - `python3 tests/doc_claims.py`: `ALL 476 checks PASSED`
  - `python3 tests/entities.py`: `ALL 3244 ENTITY CHECKS PASSED`
  - `python3 tests/features.py`: `ALL 6488 FEATURE CHECKS PASSED`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`.
- `node tools/policy/policy_lint.mjs --budgets`: `dev/governance/dimensions/D15.md` 38 lines and 830 tokens, caps 40 and 832. No cap is raised.
- `node tools/policy/policy_lint.mjs`, on the head merged with `origin/main`: `TOTAL: 0 error(s) across 58 policy file(s)`. `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.

## Red checks

none

## Forward-carry

none

## Approval

Pending: `@tvofi`'s approving review before the merge; `dev/governance/dimensions/D15.md` is policy.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
