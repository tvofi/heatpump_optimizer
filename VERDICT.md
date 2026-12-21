Fix review: merge 11d2ed29ee60a41afce94be7591fc02919d78924

Round: 2 (delta review of PR #4795, `fix/r11-hotfix-nightly-2survivors`, previous head `7375bf51f2188b8d3b26fcdcbd0382324f6134b8`, reviewed head `11d2ed29ee60a41afce94be7591fc02919d78924`, merge base `954510d617df987f472eaa025d18f43b611bc9a9`).

## Checks

- RESULT delta-merge: PASS — `0585f9ed53` merges `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`) with zero manual edits (`git merge-tree --write-tree 7375bf51f2 954510d617` equals `0585f9ed53^{tree}` = `cda7a9cb783d57b799689d282f20aee5241fd7f0`). `origin/main` at `89df4c1b29` also merges cleanly (`git merge-tree --write-tree origin/main HEAD` = `37aa50b05a801f3c92e6505c9d893cc9532aa228`, exit 0).
- RESULT delta-delivery: PASS — `11d2ed29ee` changes only `dev/programme/delivery/4795.md`, removing the trailing parenthesized local host scratch path.
- RESULT untouched-files: PASS — `custom_components/heatpump_optimizer/const.py`, `custom_components/heatpump_optimizer/power_guard.py`, and `tests/guard_pins.py` are byte-identical between `7375bf51f2` and `11d2ed29ee`. Three-dot diff against `origin/main` touches only `dev/programme/delivery/4795.md` (+1) and `tests/guard_pins.py` (+44). `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json` (`11.0.0`), `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` (`claims-for: 11.0.0`), `tests/golden/card_claimed_drift.txt` (`claims-for: 11.0.0`), `tests/closures.json`, and `tests/mutation_survivors.json` are untouched vs `origin/main` (changes vs `7375bf51f2` came solely from merging `954510d617df`). Both `const.py` and `power_guard.py` are present in `tests/closures.json` under `closures["tests/guard_pins.py"]`.
- RESULT guard-pins: PASS — `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` exited 0 (`ALL 608 GUARD PIN CHECKS PASSED`), including both `R11-HOTFIX-nightly-2survivors` checks.
- RESULT mutation-proof: PASS — `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` at `11d2ed29ee` exited 0: `SURVIVED NULL`, `KILLED const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4`, `KILLED power_guard.py:<module> CONST ea16c6a8 (20.0)`, `KILLED power_guard.py:<module> CONST ea16c6a8 (5.0)`, `KILLED power_guard.py:<module> CONST ea16c6a8 (10.05)`.
- RESULT privacy: PASS — `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` passed (`28 line(s) added since 954510d617df judged, 0 refused`, rc 0); `ref_privacy.py body-lines` on `dev/programme/delivery/4795.md` and on the three-dot diff vs `origin/main` exited 0; `ref_privacy.py guard --ref refs/heads/fix/r11-hotfix-nightly-2survivors --commits 11d2ed29ee60a41afce94be7591fc02919d78924 --over origin/main -C .` exited 0.
- RESULT governance-roles: PASS — `dev/governance/roles/` diff since merge-base is empty.
- RESULT forward-carry: PASS — PR body states `none`, matching a test-only pin of two nightly survivors with no production change.
- RESULT head-check: PASS — PR #4795 live `headRefOid` at review close is `11d2ed29ee60a41afce94be7591fc02919d78924` (matches PR body `## Head`).

## Notes

- Note: ci-pending: Live check-runs on `11d2ed29ee60a41afce94be7591fc02919d78924` had not finished at review close (`cancel-superseded`: 1 completed/success, 1 queued; `prelude`: 2 queued). All red checks from previous head `7375bf51f2` are answered in PR #4795's `## Red checks`. Wait for required checks to finish green before merging.
- Note: mutation-granularity: Extra boundary probe `MIN_EVENT_SPACING_S = 9.95` survived because `_pin_nightly_ea16c6a8` probes `9.9 s` (throttled), `10.0 s` (admitted), and `10.1 s` (admitted), a `0.1 s` lower-side step; nightly `CONST` mutations (`20.0`, `5.0`) and `10.05` are killed.
- Note: history-artifact: Ancestor commit `7375bf51f2` remains in branch history carrying the removed trailing path in `dev/programme/delivery/4795.md`; `11d2ed29ee` removes it from `HEAD` and the three-dot diff against `origin/main` is clean (`ref_privacy.py` rc 0).
- Note: base-moved: `origin/main` advanced one commit past `954510d617df` to `89df4c1b29` (`#4802`); `git merge-tree --write-tree origin/main HEAD` exits 0 with no conflicts.

## Evidence

- `evidence/delta_summary.txt`
- `evidence/mutant_run.txt`
- `evidence/privacy_and_checks.txt`
