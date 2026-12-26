Fix review: merge 58a1c10d0c072911b93a259113092c1e6f05e98d

Round 3 delta `fix-review` of `R12-OWNER-INSTALL-REPLAY` (`refs/heads/handoff/r12-owner-install-replay` at `58a1c10d0c072911b93a259113092c1e6f05e98d`, body `bd55953f7fcabee34220d293181d2ea42eb453bf`, base `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0`), continuing from the Round 2 verdict at `2c66c285b6f67ec67b465182f107980aa577986d` (`refs/heads/probe/pre-owner-install-replay-2c66c285-local`, `6dac454c`).

## Delta verified (`2c66c285b6..58a1c10d0c`)

- Scope: `git diff 2c66c285b6f67ec67b465182f107980aa577986d..58a1c10d0c072911b93a259113092c1e6f05e98d` touches only `tools/replay/install_replay.py` (+19/-6).
- `_entry_config(doc)` in `proved_row` and `bundle_row` verified independently:
  - Malformed entries (`entry` missing or non-dict, `data` missing or non-dict, `options` non-dict such as `[]`) refuse cleanly with `NOT RUN: settings not read: entry is missing or malformed` before `run_row` (verified `run_row` call count = 0; CLI `--null --install install-1 --bundle install-1=<malformed>` exits `1` naming `install-1`).
  - Empty settings (`entry.data == {}` with `entry.options == {}` or `entry.options is None`) refuse cleanly with `NOT RUN: settings not read: entry holds no stored settings` before `run_row`.
  - Valid `data` + `options` (`{}` and non-empty `options` overriding `data`) pass end-to-end through `bundle_row` -> `proved_row` -> `run_row`; `options=None` passes `_entry_config(doc)` returning `{**data}`.

## Notes, not blocking

1. Note: harness: `options=None` reaches `tests/replay.py` — `_entry_config(doc)` permits `options is None`, whereas `tests/replay.py` (`run_fixture`) runs `dict(fixture["entry"]["options"])` and raises `TypeError: 'NoneType' object is not iterable`, caught by `run_row` as `NOT RUN: the replay raised: ...` (which `replay_all` does not treat as a `settings not read:` bundle exit-1). Real Home Assistant exports always write a dict for `options`.
   Carry: R12-OWNER-INSTALL-REPLAY
2. Note: harness: default baseline still open (carried from Round 2) — `newest_release()` runs `git tag --sort=-v:refname --list v*` without `--merged HEAD`, and `replay_all` exits `0` when no row compared (only `bad_bundles` returns `1`).
   Carry: R12-OWNER-INSTALL-REPLAY
3. Note: harness: self-test mutants still open (carried from Round 2) — `self_test()` runs 18 checks without checks catching `dhw_missed_kh` summed as 0, `rooms_under_kh` summed as 0, validator refusal disabled, or raised-cycle refusal disabled.
   Carry: R12-OWNER-INSTALL-REPLAY
4. Note: register: `issue-3225` still open (carried from Round 2) — `dev/audit/config/bundles.json` retains `mixing_valve_mode: "manual"` and no `buffer_tank_temp_entity`.
   Carry: R12-OWNER-INSTALL-REPLAY
5. Note: register: `_doc` disclaimer still open (carried from Round 2) — `_doc` documents `unread` but not which described values are synthesized.
   Carry: R12-OWNER-INSTALL-REPLAY
6. Note: harness: unknown `--install` / `--bundle` exit code still open (carried from Round 2) — `install_replay.py --null --install does-not-exist` exits `0`.
   Carry: R12-OWNER-INSTALL-REPLAY
7. Note: closure: `tests/entities.py` closure for `dev/audit/config/bundles.json` still open (carried from Round 2) — `tests/closures.json` lists `dev/audit/config/bundles.json` only under `inert_reads` for `tests/class_ratchet.py`.
   Carry: R12-OWNER-INSTALL-REPLAY
8. Note: paperwork: no architecture score before and after (unchanged from Round 1/2).
   Carry: dismissed: tool only, no production line changes

## Checked (at `58a1c10d0c072911b93a259113092c1e6f05e98d`)

- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I tools/replay/install_replay.py --self-test`: exit `0`, `ALL 18 install replay checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py N-silent-zero`: exit `0`, `ok   N-silent-zero: seams=52 at its recorded 52` (`RESULT classes=1 controls_run=1 void=1 failed=0`; zero `N-silent-zero` regressions). Also `I2`, `N-finally-return`, `N-instrument-locator`, `N-silent-zero`: `RESULT classes=4 controls_run=4 void=1 failed=0`.
- `git merge-tree --write-tree origin/main HEAD`: exit `0`, tree `97e30469a9e6e7a5f35cf7c236addc4314a8f685`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main --strict`: exit `0`.
- `python3 -I tools/audit/seat/ref_privacy.py body-lines` on `bd55953f7fcabee34220d293181d2ea42eb453bf:BODY.md`: exit `0`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: exit `0` (`38 file(s) with a push site, 14 guarded, 704 line(s) added since d8f38327b872 judged, 0 refused`).
- `python3 -I tools/pr/ci_predict.py --base origin/main`: exit `0`.
- Protected files diff vs `origin/main` (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`): empty.
- `custom_components/` diff vs `origin/main`: empty. `dev/governance/roles/` diff (`merge-base...origin/main`): empty.

RESULT: merge, 0 blocking, 8 notes.
