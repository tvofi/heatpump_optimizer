Fix review: merge 0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403

bus-nonce: fc8ea2d324cfd98a1b3980a8c7718209

Round: first verdict on #4153 (packet `## Review scope: full`: no verdict or probe ref names c9ff4baa), so the whole three-dot diff over merge base d6da72aa8c was reviewed, not only the c9ff4baa..0f48fb0c delta.

## Evidence

- RESULT head: measured 0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403, the PR's live head (REST `pulls/4153` `.head.sha`), in detached worktree; `ev/HEAD.txt`.
- RESULT CI: `merge_train.py classify 0f48fb0c... --pr 4153` printed `GREEN 0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403 pending: none red: none` (rc 0); `ev/classify.txt`. `tests / nightly-status` is red, but it is not in the `owed-reds` set (coverage-ratchet, fast (3.14), mutation, typing, validate-hacs), so it owes no answer and blocks nothing. The body answers it anyway.
- RESULT merge: `git merge-tree --write-tree origin/main(da79d963bd) <head>` gives rc 0, no conflict; `ev/merge_tree.txt`.
- RESULT production diff: one line, coordinator.py:10198 `_contract_comparison`, `if kwh > 0 and len(costs) > 1:` becomes `if len(costs) > 1:`. I read the method at the head. `costs` starts as `{"hourly_spot": ...}`, and the only two insertions are each under `kwh > 0 and ...`, so `len(costs) > 1` implies `kwh > 0`. A NaN kwh fails both guards. The change is behaviour-identical, and its LINE_REVERT survivor is equivalent, as the body says.
- RESULT mutation proof (step 1), re-run myself from the ledger rather than the fixer's spec. `ev/mkspec.py` builds one mutant per `inventory()` site for every ledger row the three-dot diff adds (46 rows = 34 killed_by + 12 survivor_triage gives 51 mutants), with `old` widened until unique. Results:
  - `mutant_run.py --spec ev/spec_tests_guard_pins.py.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` gives 37 KILLED, `SURVIVED NULL` (`ev/mutants_guard_pins.txt`).
  - typing_ruler spec gives `KILLED 9554:GUARD_OFF:84888766`, `SURVIVED NULL` (`ev/mutants_typing.txt`).
  - The one entities.py mutant (a306f8ef) was not re-run by me. I rely on the body's `--in-place` run and CI's green `tests / mutation`.
- RESULT equivalence rows (12): all 12 survive guard_pins with NULL surviving (`ev/mutants_triage_guard_pins.txt`). I checked each reason against the production readers at the head:
  - `_on_power_event` 38d80b68: `PeakGuard.throttled` only reads `_last_event`, `_fuse_kw` only reads, and `state_power_kw(None)` returns None before any write.
  - `_maybe_run_fuse_advisor` a184b139: `effective_config` is `ctx._config` (coordinator.py:4224), `EntryConfig.fuse_kw` is None iff `amps <= 0`, and the ladder is all positive, so `smaller` is None.
  - ddf2c5be: max(0, min(0, d)) is 0.
  - `_entity_state` 9ebc2cb3: the mutant returns `(None, {})`, and the None id is stopped by the guard above.
  - `_forecast_arrays` d8d3b75d: every consumer slices `[:n_steps]` or indexes `i < n_steps`.
  - `_open_loop_plan_value` 78b040fc: `covering_index` puts entry 0 at `starts[0]`.
  - `_confidence_margins` 789d92ca: the Sterbenz/2**-53 argument holds for trust in [0.5, 1], and damp > 0.5 otherwise.
  - The remaining rows (cdf855f8, 1fcdcb9f, 43fd1c3a x2, 84888766 `_indoor_humidity_value`) were read and accepted.
  - The three design departures (8531, 8718, 9584) are correctly equivalent, not killable.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, `ALL 594 GUARD PIN CHECKS PASSED` (`ev/kernels_guard_pins.txt`).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)` at the head over base d6da72aa8c (`ev/vacuous_probe.txt`). The one revert is the equivalent refactor above.
- RESULT scopes.json (instrument-self-tests repair): at the head, `check_scopes.py --repo .` exits 0 and `--self-test` prints `SELF-TEST passed (every perturbed scope refused)` (`ev/check_scopes.txt`). The re-cut moves `tests/g*` to another seat rather than raising `max_units`, so no budget moved.
- RESULT steps 4/5: `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are untouched in the three-dot diff. No fixture claims are needed, because the production change is behaviour-identical. CI `tests / replay` is green.
- RESULT D12 (round note): the body's matrix lists each reached axis row with a named check or an argued equivalent row. The production delta is behaviour-identical on every configuration, so the null control (unconfigured installs unchanged) holds by construction. No reachable row is missing.
- RESULT step 14: no budget, closures, INERT or golden file moves. The ledger rows are earned by the kills re-run above.
- Figure not re-derived: the body says "29 `killed_by` + 7 drained `killed_by` rows added, 2 stale rows removed". The three-dot diff at this head shows 34 killed_by files added and 2 deleted (`8635e542` x2). The drained `features.py` row and main's own merges probably account for the gap, but I could not re-derive the body's 36 under its stated rule. The kill-rate claim (41/53, 12 equivalent) is consistent with the 34 pinned anchors plus the 7 drained pins. Carry: dismissed: evidence, not a finding

## Notes

- Note: figure: the body's ledger row count (29 + 7 added) does not match the 34 killed_by files the three-dot diff adds at this head. This is paperwork only, and no code is affected. Carry: dismissed: paperwork figure, no code or test consequence
