# Receipt: r12-post1500-w3-fix-install-replay-carries

- Base: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- Handoff ref: `refs/heads/handoff/r12-install-replay-carries`
- Handoff commit: `627b671c1ad295a22e584397fd510b0ee17b2988`
- Probe ref: `refs/heads/probe/fix-install-replay-carries-6e95c0e9`
- Changed files: `tools/replay/install_replay.py`, `dev/audit/config/bundles.json`, `tests/entities.py`

## Notes closed (3-7) and verified (8)

- (3) `newest_release()` uses `git tag --merged <head> --sort=-v:refname --list v*` and `_check_baseline_ref()` (`git cat-file -e <ref>^{commit}`); `main()` verifies `--baseline` before exporting; `replay_all()` counts `compared` rows across described and bundle pairs and exits 1 with `refused: compared 0 rows` when `compared == 0`.
- (4) `self_test()` adds a hand-made horizon check on `plan_figures()` (`price=3.25`, `dhw_missed_kh=3.0`, `rooms_under_kh=0.5`, `rooms_over_kh=0.75`, `starts=2`, `steps=3`), an options-flow validator refusal check (`min_temperature=25.0, max_temperature=20.0`), a raised-cycle refusal check (`RuntimeError("planted boom")` in the copied `coordinator.py`), plus checks for unknown `--install` labels, 0 compared rows, `newest_release()`, and `_check_baseline_ref()`. All 5 mutants from `probe/pre-owner-install-replay-9d7b2d4c-local:verdict.md` note 4 are killed (5/5 killed, 0 survivors).
- (5) `issue-3225` in `dev/audit/config/bundles.json` aligned with public issue #3225 (`topology_layout: single_tank_valve`, `mixing_valve_mode: smart_write`, `buffer_tank_temp_entity: true`). `_doc` notes that synthetic replay gives `buffer_tank_temp_entity` and `dhw_temp_entity` their separate default readings from `install_replay.ENTITIES` rather than one shared probe value. Plain day, 30 min replay before -> after: `price=31.673 dhw_missed_kh=105.293 starts=8` -> `price=31.392 dhw_missed_kh=89.49 starts=6`.
- (6) `dev/audit/config/bundles.json` `_doc` names synthetic placeholders absent from the referenced public issues (solar sizes `pv_peak_kw`: 6.0 on `issue-3225`, 5.0 on `issue-3289`, 8.0 on `issue-4001`, 7.0 on `issue-4244`, 6.0 on `issue-3616`, plus `pv_enabled` and `issue-4244`'s `pv_forecast_entities`; and `dhw_tank_volume`: 500.0 on `issue-3616`). Each affected entry carries an `assumed` key list validated by `tests/entities.py`.
- (7) `unknown_installs()` added and enforced in both `main()` (before `export_tree()`) and `replay_all()` (exit 1 with `refused: unknown install label(s): ...`), pinned in `self_test()` and `tests/entities.py`.
- (8) Verified `tests/closures.json`: `tools/replay/install_replay.py` is in `closures["tests/entities.py"]` and `dev/audit/config/bundles.json` is in `inert_reads["tests/class_ratchet.py"]` (not yet in `inert_reads["tests/entities.py"]`; left for CI closure autofix rather than hand-editing). `tests/closure.py check` requires `--in-dir` from a recorded Linux run; `tests/closure.py no-copies` passed.

## Verification

- `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --self-test`: PASS (`ALL 31 install replay checks PASSED`, exit 0)
- 5-mutant proof against `install_replay.py --self-test`: `5/5 killed, 0 survived`
  - `bulk_copy_exclusion_off`: KILLED (`5 of 31 install replay checks FAILED`)
  - `missed_hot_water_zero`: KILLED (`1 of 31 install replay checks FAILED`: `dhw_missed_kh: 0.0`)
  - `rooms_under_zero`: KILLED (`1 of 31 install replay checks FAILED`: `rooms_under_kh: 0.0`)
  - `validator_refusal_off`: KILLED (`1 of 31 install replay checks FAILED`: `a configuration refused by the options flow is not run [None]`)
  - `raised_cycle_refusal_off`: KILLED (`1 of 31 install replay checks FAILED`: `a cycle that raises is refused [no cycle published a plan]`)
- `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --install issue-4239 --day plain --interval 30`: PASS (`baseline: v11.3.1`, `price=18.69 dhw_missed_kh=0.042 rooms_under_kh=0.0 rooms_over_kh=0.0 starts=8 | same`, exit 0)
- `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --baseline v99.99.99`: PASS refusal (`baseline ref 'v99.99.99' is not fetched locally: fetch tags or pass --baseline`, exit 1)
- `python3 tests/closure.py no-copies`: PASS (exit 0)
- `python3 tests/mutation_table.py --scope changed --base origin/main --max 0`: PASS (`MUTATION TABLE PASSED (empty scope)`, 247 unpinned sites unchanged, exit 0)
- `python3 tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`, exit 0)
- `python3 tools/audit/enumerate.py d15-installs`: PASS (`install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`, exit 0)
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: timed out at 600s command limit around line 34560 of 53790 (exit -1); all 5 `install replay:` checks printed `ok` before timeout (full run left to CI).
- `PYTHONPATH=tests/hastub python3 tests/replay.py`: timed out at 600s command limit inside `install-away.json` (exit -1; full run left to CI nightly slow job).

## Privacy

- `tools/audit/seat/ref_privacy.py guard` run on both handoff commit and probe receipt before pushing.
