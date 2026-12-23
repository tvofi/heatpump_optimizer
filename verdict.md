Fix review: blocked 69d561b4f4270b7181dc5a446749ea82dfa682ca class-open: cold restarts before the window's start replay as restarts at its first cycle (also mutation-vacuous: M7-main-print-deleted)

Round 1, full scope, at the handoff. Base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7. Main read at e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea.

## Blocking

1. class-open: the predicate's unguarded domain. `run_fixture` replays every `controls.cold_restarts` instant with `_ts(cold_restarts[0]) <= t`, with no lower bound at the window's start. `trim_replay` moves the window and leaves `controls` whole. D15 step 8 tells the seat to run `debug_replay.py --start/--end` over one anomaly's window, so on a replay half listing several restarts each earlier one is replayed at the window's first cycle and printed as if it happened there.
   - One restart at 2026-01-14T23:30Z, window 01:00Z to 02:00Z on 2026-01-15, which holds no restart: one `cold_restart` line, at 01:00Z. Expected none. This is a false reproduction of `unsolved_publish`.
   - Restarts at 23:30Z, 00:15Z and 01:30Z, same window: three lines, two of them at 01:00Z. Expected one.
   - Perturbation: dropping the instants before `start` in `run_fixture` gives 0 and 1 lines; the body's own one-restart case stays at 1.
   - Asked: bound the instants to the window, with a check holding a restart before the window's start. `reloads` and `away` share the `<= t` form, but there an earlier event can set state the window needs; they are not asked for.
   Carry: dismissed: fixed in this pull request, which the block holds

2. mutation-vacuous: M7-main-print-deleted. The body says the arm is visible where the seat looks because `debug_replay.py` prints a line per restart, and the second commit exists for that. Deleting the two lines in `main()` that print them returns the command line to its old silence, and nothing fails: all checks pass on that mutant in `entities.py` (`ALL 3244 ENTITY CHECKS PASSED`), the only test script that imports `debug_replay`, and in `class_ratchet.py`, `debug_collect.py` and `doc_claims.py`. `features.py`, the fifth script the gate selects, was not run on it; it does not import `debug_replay`. The body's M5 and M6 mutate the helper `cold_restart_lines`, which its check calls directly; no check runs `main()`.
   - Asked: a check that reads `main()`'s own output for a fixture with a cold restart.
   Carry: dismissed: fixed in this pull request, which the block holds

## Verified

- Mutants M1 to M6, rebuilt by this reviewer from the body's descriptions: each fails the checks the body names. Unmutated control: 13 checks, 0 failed.
- Both ends, body's window: no `cold_restart` line at the base, one at the head with `not_run`, `solve_time_ms` 0, `action_mode` null, `inputs_read` true. The five counts are 0 at both.
- Null control: `controls.reloads` in the same place prints no line.
- A restart off the cycle grid (01:07Z) replays at the next cycle, 01:30Z.
- Away: `install-away.json` cut to two cycles around its reload (15:30Z to 16:00Z, step 15; the body cut 15:45Z to 16:15Z): `results` and `away` are equal at the base and the head.
- Another topology: `install-away.json` with a cold restart gives one `not_run` line, and the five counts are 0.
- Claims: `env_drift.py --all` against the merge base: no unclaimed drift and no stale fixture over 57 scenarios. Against `origin/main` it prints 4 unclaimed; this branch touches no production or golden file, and they are absent against the merge base.
- `VERSION`, the manifest, the notes heading, budgets, closures and goldens are untouched. `Architecture score: dS +0.0000 NULL`. D15.md: 38 lines and 830 tokens, caps 40 and 832. `rules_sync.mjs --check` ok.
- `git merge-tree --write-tree origin/main` exits 0. The body's head SHA is the handoff's tip.
- D12: no production line is written, so no axis is reached.

## Not verified

- The body's 89 and 91 check totals, and the script totals at the unmutated head, were not re-run here.
- pending-ci: gate (no pull request yet).

Note: harness: the mutants and window cases are the reviewer's own instruments, in `ev/`; round 11's D15 finder row scan reads a real bundle, which is not in the tree, so it was not run.

RESULT cold_restart_lines_window_without_restart=1 unit=count expected=0
RESULT cold_restart_lines_three_restarts_one_in_window=3 unit=count expected=1
RESULT mutants_survived=1 unit=count of=7
