Round 12 group `R12-HARN-D15-INPUTS`: what a D15 seat needs to reproduce `unsolved_publish` (D15 step 8) and to be handed more than one bundle. This head repairs PR #4881 after the block at 69d561b4f4270b7181dc5a446749ea82dfa682ca.

- **The cold-restart arm.** `tests/replay.py`'s `run_fixture` reads `controls.cold_restarts`, a list of ISO instants. At each it builds the coordinator with no unload handover, so setup's first refresh reads the inputs and publishes the not-run payload; the row is returned under `cold_restarts`. `controls.reloads` hands the last publish over, so it cannot show this.
- **Only the window's own restarts.** `cold_restarts_in_window` keeps the instants in `[start, end)`, in order. A restart before the window no longer replays at its first cycle.
- **It is visible where the seat looks.** `tools/replay/debug_replay.py` prints one `RESULT cold_restart=` line per restart, and `RESULT cold_restart_not_replayed=` for one that falls in the window after its last cycle, which was dropped without a word.
- **Order within a cycle.** A cold restart runs after the cycle's readings are set, so its first refresh reads them. Away commands and reloads stay where they were.
- **Naming a bundle.** `dev/governance/dimensions/D15.md` has each bundle named in the task as `LABEL=PATH`, the label being the one `enumerate.py d15-installs` prints.

**What a seat must do differently** (policy): a D15 seat takes its bundles as `LABEL=PATH`, and reproduces `unsolved_publish` by putting `controls.cold_restarts` in the replay half it replays. The other D15 edits shorten sentences to stay under the file's caps. This repair leaves D15.md as it was reviewed.

The second bundle itself is not here: it stays on the owner's host with D15's local seats. `debug_replay.py` is not in the roster entry's `files`; it is added because the brief asks that the anomaly reproduce through it.

**The review's findings, each answered:**

1. `class-open`, restarts before the window: fixed. The class is an instant's place against the window: before it, at its start, on or between cycles, after the last cycle, at its end, after it. Each has a check. The filter sits in `run_fixture`, which all four of `debug_replay.py`'s windows (whole bundle, `--trace`, `--offender`, `--start/--end`) go through, and not in `trim_replay`, which `--trace` and a whole bundle do not call. `reloads` and `away` keep their `<= t` form: an earlier one sets state the window needs, as the review says.
2. `mutation-vacuous`, M7: fixed. `debug_replay.gate_checks` runs the command line in an interpreter of its own and reads its output.
3. Note, round 11's row scan needs a real bundle, which is not in the tree: still so, and not run here either.

## Head

19aaa981c9fcacf3961a2dead26633559e700869

Measured 2026-12-23T17:04Z. Base ed93672c04138000de371b57df5c5c09f228bab3, which was `origin/main`'s tip.

## Mutation proof

By hand in worktrees of the head, one edit each, running `replay.cold_restart_checks()` and `debug_replay.gate_checks()`. Unmutated: 15 checks, 0 failed. All 15 mutants fail at least one check. "CLI" is `debug replay: the command line prints one cold_restart line for the restart its window replays ...`; "window" is `control:cold_restart:only_the_windows_own_in_order`.

- The new check alone, on the reviewed code before the fix: CLI fails, with a `cold_restart` line at 01:00Z for a restart at 00:15Z.
- M1, the restart is handed `coord.data`: `after_solved_cycle_publishes_not_run`, CLI.
- M2, `skip_first_solve=False`; M3, the row is not recorded; M4, the readings are cleared first: that check, `at_cycle_zero_publishes_not_run`, CLI.
- M5, no line printed: CLI and the `cold_restart_lines` check. M6, only the first: the `cold_restart_lines` check.
- M7, the review's survivor, the print in `main()` deleted: CLI.
- M8, no lower bound; M9, no upper bound; M11, the end included; M12, unsorted: window and CLI. M10, the start excluded: window and `at_cycle_zero_publishes_not_run`.
- M13, the not-replayed list emptied; M14, its line not printed; M15, `run_fixture` ignores the filter: CLI.

## Null control

- The window below with `controls.reloads` in place of `controls.cold_restarts`: no `cold_restart` line at either end, and `control:cold_restart:null_reload_records_none` holds.
- Each cold-restart window at the base: exit 0 and no `cold_restart` line, so the control was ignored there.

## Figures

- `PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --fixture <F> --start 2026-01-15T01:00:00+00:00 --end 2026-01-15T02:00:00+00:00 --step-minutes 30`, `<F>` being `tests/replay/synthetic-dhw-only.json` with the restarts named; `cold_restart` lines at the reviewed code, then at this head:
  - 01:30Z: 1, then 1, with `"optimization_status": "not_run"`, `"solve_time_ms": 0`, `"action_mode": null`, `"inputs_read": true`.
  - 23:30Z the day before: 1 at 01:00Z, then 0.
  - 23:30Z, 00:15Z and 01:30Z: 3, two at 01:00Z, then 1 at 01:30Z.
  - 01:45Z, 02:00Z and 03:00Z: 0, then 0 and one `cold_restart_not_replayed` line, for 01:45Z.
  - `finite`, `unit`, `no_default`, `agreement` and `cycle` are 0 in every one of these runs.
- The predicate's domain, in `control:cold_restart:only_the_windows_own_in_order`: 181 instants, every minute from an hour before a one-hour window to an hour after it, newest first, in three UTC offsets; 60 kept, in order.
- `git grep -nE "run_fixture\(" -- '*.py' '*.mjs' '*.sh'`: 14 lines, one the definition. The filter is inside it, so the 13 calls all take it; only `debug_replay.py` and `cold_restart_checks` pass the control.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/replay.py --one <copy of tests/replay/install-away.json> --step-minutes 15`, the window cut to 15:30Z to 16:00Z around its reload: two cycles, 0 offenders at each end; `results` and `away` (the reload and the plan each cycle gave) are equal at the base and the head.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 5 script(s) run, 39 scoped out.` Those five, with `PYTHONPATH=tests/hastub`:
  - `python3 tests/class_ratchet.py`: `RESULT classes=18 controls_run=15 void=2 failed=0`
  - `python3 tests/debug_collect.py`: `ALL 201 DEBUG COLLECT CHECKS PASSED`
  - `python3 tests/doc_claims.py`: `ALL 478 checks PASSED`
  - `python3 tests/entities.py`: `ALL 3265 ENTITY CHECKS PASSED`
  - `python3 tests/features.py`: `ALL 6488 FEATURE CHECKS PASSED`
- `python3 tests/env_drift.py --all ed93672c04138000de371b57df5c5c09f228bab3`: no unclaimed drift and no stale fixture over 57 scenarios.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff ed93672c04138000de371b57df5c5c09f228bab3`: `Architecture score: dS +0.0000 NULL`.
- `node tools/policy/policy_lint.mjs --budgets`: `dev/governance/dimensions/D15.md` 38 lines and 830 tokens, caps 40 and 832. No cap is raised.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`. `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.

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
