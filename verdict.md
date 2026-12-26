Fix review: blocked 2c66c285b6f67ec67b465182f107980aa577986d head-moved: measured 2c66c285b6f67ec67b465182f107980aa577986d, head is 58a1c10d0c072911b93a259113092c1e6f05e98d
pending-ci: gate

Round 2 delta review of `refs/heads/handoff/r12-owner-install-replay` pinned at `2c66c285b6f67ec67b465182f107980aa577986d` against base `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`), following Round 1 (`9d7b2d4cc93b1567df16c0f3fc390270bd25d5fc`, verdict `e67639c3`). Measured independently on Linux from a full (`--no-tags`, non-shallow) detached worktree at `2c66c285b6f67ec67b465182f107980aa577986d`. The planted bundles and checks below are this reviewer's, not a finder's.

## Head move detected before posting (step 12)

Re-reading `refs/heads/handoff/r12-owner-install-replay` and `refs/heads/handoff-body/r12-owner-install-replay` via `git ls-remote origin` before pushing showed both refs moved off the pinned SHAs:

- `refs/heads/handoff/r12-owner-install-replay`: `2c66c285b6f67ec67b465182f107980aa577986d` -> `58a1c10d0c072911b93a259113092c1e6f05e98d` (`fix(audit): validate entry mapping without N-silent-zero fallback`; 1 file changed: `tools/replay/install_replay.py`, 19 insertions, 6 deletions).
- `refs/heads/handoff-body/r12-owner-install-replay`: `f4ed0bef19545835540b5060c2310203ac990aec` -> `bd55953f7fcabee34220d293181d2ea42eb453bf` (`## Head` updated to `58a1c10d0c072911b93a259113092c1e6f05e98d`).

Per `dev/governance/roles/fix-review.md` step 12, because `58a1c10d0c072911b93a259113092c1e6f05e98d` modifies `tools/replay/install_replay.py` (replacing `doc.get("entry") or {}` / `entry.get("data") or {}` / `entry.get("options") or {}` with `_entry_config(doc)`), the verdict at the pinned SHA cannot be posted as `merge` and does not carry across that diff.

- **Surviving unchanged in `58a1c10d0c`**: `dev/audit/config/bundles.json` (`issue-4242` and `install-1`'s `unread` list), `.github/workflows/tests.yml`, `tests/closure.py`, `tests/closures.json`, `tests/entities.py`, `tests/replay.py`, protected files, and `custom_components/` (zero diff).
- **Needs verification at `58a1c10d0c`**: `tools/replay/install_replay.py` (`_entry_config(doc)` and malformed-entry refusal before `run_row`), `--self-test` / planted malformed-entry bundle test, `git merge-tree`, `ref_privacy.py`, and `class_ratchet.py` (`N-silent-zero`).

At the pinned head `2c66c285b6f67ec67b465182f107980aa577986d`, both Round 1 blocking findings were **resolved** with no new blocking code/test/harness defect found during independent testing.

## Prior blocking findings at `2c66c285b6` (both resolved)

Delta scope at `2c66c285b6`: `eb163fcd95` merges `origin/main` (`d8f38327b8`) with the exact same 7-file diff stat as `9d7b2d4cc9` against its merge base; `2c66c285b6` changes only `dev/audit/config/bundles.json` and `tools/replay/install_replay.py` (no changes under `custom_components/`).

1. **Bundle settings proof — resolved at `2c66c285b6`.** Both `described_row` and `bundle_row` call `proved_row`, which checks that `entry.data` merged with `entry.options` is non-empty and runs `settings_proof_from` over every stored key outside the bundle row's `unread` list. A failing `current` bundle prints `NOT RUN: settings not read: ...` and causes `replay_all` to exit `1`. Independently tested via CLI (`python3 -I tools/replay/install_replay.py --null --install install-1 --bundle install-1=<file>`) with planted bundles built from `synthesize` (1-step window):
   - valid config: `rc=0`, `price=20.174 dhw_missed_kh=0.033 rooms_under_kh=0.0 rooms_over_kh=0.0 starts=8 | same`;
   - wrapped under `options` inside `entry.data`: `rc=1`, `NOT RUN: settings not read: options was never read`;
   - wrapped under `options` inside `entry.options`: `rc=1`, `NOT RUN: settings not read: options was never read`;
   - misspelt key (`pv_peek_kw`): `rc=1`, `NOT RUN: settings not read: pv_peek_kw was never read`;
   - empty `entry` (`data: {}, options: {}`): `rc=1`, `NOT RUN: settings not read: entry holds no stored settings`;
   - unknown unlisted key (`bogus_key`): `rc=1`, `NOT RUN: settings not read: bogus_key was never read`;
   - key listed in `install-1`'s `unread` (`solar_location`): `rc=0`, `price=20.174 dhw_missed_kh=0.033 rooms_under_kh=0.0 rooms_over_kh=0.0 starts=8 | same`.
   Checked all 13 keys in `install-1`'s `unread` list against `EntryConfig` and `custom_components/heatpump_optimizer/*.py`: 11 (`after_save`, `building_era`, `building_foundation`, `building_preset_enabled`, `building_structure`, `debug_collect_enabled`, `dso_product`, `modbus_prefill_prefix`, `name`, `prefill_offer`, `tibber_token`) are not `EntryConfig` fields; `heated_area_m2` is read only by setup/preset modules (`presets.py`, `quick_setup.py`, `assistant.py`, `config_flow.py`); `solar_location` is read only by `coordinator._solar_location()` for Open-Meteo forecasts. `debug_ingest.load_bundle` leaves `replay.entry` unchanged.
2. **`issue-4242` configuration — resolved at `2c66c285b6` (survives unchanged in `58a1c10d0c`).** `dev/audit/config/bundles.json` stores `{"pump_duty_mode": "control", "heat_pump_duty_entity": true, "heat_pump_switch_entity": true, "heat_pump_mode_entity": true}`. All described installs pass `validator_errors` across all 7 days x 2 intervals (`{}`). Independent run (`--null --install issue-4242 --install issue-4239 --day plain --interval 30`):
   - `issue-4242 plain@30`: `price=19.329 dhw_missed_kh=0.0 rooms_under_kh=0.0 rooms_over_kh=0.0 starts=5 | same`;
   - `issue-4239 plain@30`: `price=18.69 dhw_missed_kh=0.042 rooms_under_kh=0.0 rooms_over_kh=0.0 starts=8 | same`.
   Matches Round 1's measurement for `control` with switch and mode select; no longer identical to `issue-4239`.

## Notes, not blocking

3. Note: harness: default baseline still open — `newest_release()` runs `git tag --sort=-v:refname --list v*` without `--merged HEAD`, and `replay_all` still exits `0` when no row compared (only `bad_bundles` returns `1`). In this clone the newest fetched tag is `v10.4.22`, which is merged into `HEAD`.
   Carry: R12-OWNER-INSTALL-REPLAY
4. Note: harness: self-test mutants still open — `self_test()` grew from 13 to 18 checks (5 bundle-proof checks added), still without checks that catch `dhw_missed_kh` summed as 0, `rooms_under_kh` summed as 0, validator refusal disabled, or raised-cycle refusal disabled.
   Carry: R12-OWNER-INSTALL-REPLAY
5. Note: register: `issue-3225` still open — `dev/audit/config/bundles.json` retains `mixing_valve_mode: "manual"` and no `buffer_tank_temp_entity`.
   Carry: R12-OWNER-INSTALL-REPLAY
6. Note: register: `_doc` disclaimer still open — `_doc` documents the optional `unread` field, but still does not state which described values (e.g., solar sizes, 500 l tank) are synthesized.
   Carry: R12-OWNER-INSTALL-REPLAY
7. Note: harness: unknown `--install` exit code still open — `python3 -I tools/replay/install_replay.py --null --install does-not-exist` printed no row and exited `0`. (An unknown `--bundle` label is similarly ignored.)
   Carry: R12-OWNER-INSTALL-REPLAY
8. Note: closure: `tests/entities.py` closure for `dev/audit/config/bundles.json` still open — `tests/closures.json` lists `dev/audit/config/bundles.json` only under `inert_reads` for `tests/class_ratchet.py`, not under `tests/entities.py`.
   Carry: R12-OWNER-INSTALL-REPLAY
9. Note: paperwork: the pinned body ref `f4ed0bef19545835540b5060c2310203ac990aec` named prior head `9d7b2d4cc93b1567df16c0f3fc390270bd25d5fc`; the live body ref `bd55953f7fcabee34220d293181d2ea42eb453bf` now names `58a1c10d0c072911b93a259113092c1e6f05e98d`.
   Carry: R12-OWNER-INSTALL-REPLAY
10. Note: paperwork: no architecture score before and after (unchanged from Round 1).
    Carry: dismissed: tool only, no production line changes

## Checked (at `2c66c285b6f67ec67b465182f107980aa577986d`)

- `git merge-tree --write-tree origin/main HEAD`: exit `0`, tree `8ee5b5d0af2e4ec0e1e347b1faaf553ea5135998`.
- `python3 -I tools/replay/install_replay.py --self-test` (`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`): exit `0`, `ALL 18 install replay checks PASSED` (including all 5 new bundle-proof checks).
- `python3 -I tools/audit/seat/ref_privacy.py`:
  - `guard --ref refs/heads/handoff/r12-owner-install-replay --commits 2c66c285b6f67ec67b465182f107980aa577986d --over d8f38327b87267b91f14ac81d5583ce166e986e0 --strict`: exit `0`.
  - `body-lines` on pinned `BODY.md` (`f4ed0bef`): exit `0`.
  - `--check --ref 2c66c285b6f67ec67b465182f107980aa577986d`: exit `0` (`691 line(s) added since d8f38327b872 judged, 0 refused`).
- `python3 -I tools/audit/enumerate.py d15-installs`: exit `0` (`install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`).
- Protected files diff vs `origin/main` (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`): empty.
- `custom_components/` diff vs `origin/main`: empty. `dev/governance/roles/` diff (`merge-base...origin/main`): empty.
- Not run here: `tests/entities.py`, full gate, `class_ratchet.py` (`N-silent-zero`), full `issue-4242` vs `issue-4239` across all 14 day/interval arms (canceled after `plain@30` matched Round 1 exactly, to limit shared VM contention), architecture score, CI check runs (no pull request named in brief), real `install-1` bundle (not in tree), and any execution at `58a1c10d0c072911b93a259113092c1e6f05e98d`.

RESULT: blocked, 1 blocking (head-moved), 8 notes.
