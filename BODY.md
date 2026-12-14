Replay fixtures and test data use the tree's placeholders, and the generators keep it that way.

- `tests/replay/`: the recorded-day fixture is renamed to the dateless `install-away.json`, every reference updated; its entry location is the tree placeholder pair at the export's two decimals.
- The committed fixture's quick-setup building answers are the questionnaire's own defaults. The export and the debug bundle's replay half keep carrying every answer (`replay_doc.conf_keys` is unchanged): `presets.house_grade` grades against them. `tests/debug_collect.py` now records the keys `house_grade` reads at the call and requires each to be in `conf_keys`, and the replayed entry to grade as the install does.
- `tools/replay/cut_day.py`: `on_grid` moves each away and reload time up to the lane grid instant that applies it, so a fixture keeps no time finer than the lane reads; the committed fixture takes the same rule.
- `tests/replay.py`: `fixture_identity_offenders` (a committed fixture's name carries no date, its entry location is `PLACEHOLDER_LOCATION`, its building answers are the questionnaire defaults) and `cut_day:control_times_on_the_lane_grid`.
- `open_meteo.py`: the module docstring states the timestamp check without a location or a date; the live test re-verifies it.
- `tools/audit/seat/ref_privacy.py`: the content check reads a gzip blob decompressed (`blob_text`), closing the compressed-record gap its docstring listed.
- `tests/open_meteo.py`: one `PLACE_LAT, PLACE_LON` placeholder constant instead of eleven literal pairs.
- `tests/solar_alignment.py`: the same placeholder constant for its five clients (the client reads the location only to match an entry and address a fetch). The round-10 identifiability study harnesses use the placeholder site by default (`owner_rows.py` takes `--lat/--lon`).
- Placeholder entity ids (`PLACEHOLDER_ENTITIES`) in fixtures, card tests and harnesses; install-neutral wording in records, briefs, comments and recorded logs.

Policy: one sentence of `dev/governance/decisions/0012-process-diet-and-round-cadence.md` changes wording only (what a seat must do is unchanged); it needs the owner's approving review.

## Head

`8d9d54d2325f1ce9f2f55f4b84af7bbc27a3ea73` (`2026-12-14T10:08:04Z`) merges `origin/main` `3d7b9f6f88b39f038ec22b5887984ea524913536` (`#4240`) into PR `#4287` (`665b2d5497699a4496d45e28fb4247b54212b17b`), resolving the 1-file merge conflict in `tests/replay.py` by unioning `#4240`'s `COST_BUDGETS` (`cpu_ratio: 1064.6876` and 6-line doc comment) and fifth `COST_CUTS` entry (`b392e366cd`, `from: "2026-12-12T17:30:00Z"`, `factor: 1.3273`) under `#4287`'s `install-away.json` rename while retaining clean auto-merges in `tests/closures.json` (`LEDGER-MERGE`) and `tests/features.py`. `git merge-tree --write-tree` against current `origin/main` (`6c144025f8a133b7da92805306946a22d2fdd83a`, `#4271`) is clean (`e392e88a86d80e3f44d27e36417bffe09be165da`).

`665b2d5497699a4496d45e28fb4247b54212b17b` merges the authored code head `9dd74c5d16a44b5ca771c3e66a94b585fc1143a9` and then merges origin/main `e44d291e34` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head, and then adds one commit containing only this PR's own row, `dev/programme/delivery/4287.md`.

`9dd74c5d16a44b5ca771c3e66a94b585fc1143a9` (merge of `origin/main` through `e44d291e34` onto `dd8ba16e34` with `claimnotes`/`ledgermerge` installed: `18d6985be1` union-resolved `dev/programme/rosters/wave-r10-groups.json` and `dev/programme/rosters/wave-r11-groups.json` preserving `origin/main`'s newer `resume` stages/SHAs and issues alongside `#4287`'s placeholder renames and shortened docstring sentences `<= 40` words in `custom_components/heatpump_optimizer/open_meteo.py` and `tests/replay.py`; `635ef13fe6` union-resolved `tests/open_meteo.py` with `origin/main` `93c408370c` `#4286` preserving `_point_client` alongside `PLACE_LAT`/`PLACE_LON` client setup; `9dd74c5d16` cleanly merged `v10.4.7` stamp `e44d291e34`; earlier commits `8dde6f8b`, `e75fb36f`, `ac2267b6`, `788829ee`, `2feaa2b6`, `dd8ba16e`), base `e44d291e342383d22105b3c292b3e2a1c6b4b490`. Targeted conflict-repair checks at `8d9d54d232` ran on Python 3.14; earlier runs at `9dd74c5d16` and `dd8ba16e34` marked [3.11].

## Mutation proof

- `PROOF tools/audit/seat/ref_privacy.py:707 GUARD_OFF: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit` (`tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'tools/audit/seat/ref_privacy.py:707 GUARD_OFF' --cmd 'python3 -I tools/audit/seat/ref_privacy.py --self-test'`).
- `PROOF conf_keys_drops_building_era: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe --diff origin/main...HEAD --spec <conf_keys without CONF_BUILDING_ERA> --cmd 'python3 tests/debug_collect.py'`).
- By hand, each in a `git archive` copy, the check `tests/replay.py:sanitiser_checks` [3.11] (null: 133 checks, 0 failed):
  - `cut_day.py` `away_events` append reverted: FAIL `cut_day:away_command_from_the_paired_switch_restart_skipped`, FAIL `cut_day:control_times_on_the_lane_grid`.
  - `cut_day.py` `reloads` return reverted: FAIL `cut_day:reload_is_every_published_entity_gone_and_no_input`, FAIL `cut_day:control_times_on_the_lane_grid`.
  - `fixture_identity_offenders` date arm removed, or its answers arm: FAIL `control:fixture_identity_names_each`.
  - fixture location moved off the placeholder: FAIL `fixture_identity:install-away.json`.

## Null control

- `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main` [3.11]: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`. Both claim files byte-identical to the base.
- `tests/replay.py --one` of the fixture at the base against `install-away.json` at the head [3.11]: 16 cycles, 85 entities, every invariant count 0 at both ends, and the 16 per-cycle away observations equal field for field.
- `card_drift.mjs` is differential over one set of states and the card changed in a comment only, so no card state is expected to move (run owed, below).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` at `8d9d54d232`: `claims hygiene: origin/main ok` (`tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` byte-identical to `origin/main` `6c144025f8a1` and `3d7b9f6f88b3`).

## Figures

- Gate scope: `python3 tests/closure.py select --diff dc0facbae733 --workdir $D` printed `MODE: FULL -- every test script runs, nothing is scoped out.` (a deleted path no recorded closure names: the rename).
- `python3 tests/structure.py` [3.11]: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/replay.py` [3.11]: 211 of 212; the failing check is the lane wall-time headroom on a loaded local box (load average 40-80), every invariant green.
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py` [3.11]: `ALL 196 DEBUG COLLECT CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/open_meteo.py` [3.11]: `ALL OPEN-METEO CHECKS PASSED`.
- `python3 tests/closure.py selftest` [3.11]: `ALL 118 closure shrink pins PASSED`.
- `python3 -I tools/audit/seat/ref_privacy.py --self-test`: `134 checks, 0 failed`; `--check --ref HEAD` at `8d9d54d232`: `0 refused` (`34 file(s) with a push site, 13 guarded, 1236 line(s) added since 3d7b9f6f88b3 judged`).
- `PYTHONPATH=tests/hastub python3 tests/replay.py` targeted checks at `8d9d54d232`: `controls: 44 checks, 0 failed`, `sanitiser_checks: 139 checks, 0 failed`, `synthetic_reproduces: ('synthetic_reproduces', True, 'rc=0 regenerated=120342 B committed=120342 B')`, `away_covered_offenders: []`, `arms_skip_offenders: []`; the full lane last ran at `dd8ba16e34`.
- `python3 -I tools/audit/seat/tmp_paths.py --check --ref HEAD` at `8d9d54d232`: `0 refused, 0 stale allow entries`.
- `PYTHONPATH=tests/hastub python3 tests/solar_alignment.py` [3.11]: `ALL SOLAR ALIGNMENT CHECKS PASSED`, the same checks before and after.
- D12: the production diff is comment-only (`open_meteo.py`, `replay_doc.py`, `coordinator.py` and the card's docstrings and comments); `replay_doc.conf_keys` is unchanged against the base. Null: 56 goldens identical.
- `python3 tests/structure.py` at `8d9d54d232`: `ok 84 counting rules hold`, `STRUCTURE RATCHET PASSED` (zero diff in `tests/structure_budgets.json` against `3d7b9f6f88b3`).
- `python3 -I tools/policy/budget_raise_gate.py --base 6c144025f8a133b7da92805306946a22d2fdd83a --head 8d9d54d2325f1ce9f2f55f4b84af7bbc27a3ea73 --pr 4287` at `8d9d54d232`: `RESULT budget_raises=0 count`, `PASS: no budget raise; no owner review is owed`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at `8d9d54d232`: `ALL 473 checks PASSED` (`RESULT base=3d7b9f6f88b3 files=229 long_units_base=2262 long_units_head=2262`).
- `python3 tests/comment_ratchet.py` at `8d9d54d232`: `RESULT base=3d7b9f6f88b3 files=229 long_units_base=2262 long_units_head=2262`; `comment_ratchet: OK`.
- `node tools/policy/brief_lint.mjs` at `8d9d54d232`: `TOTAL: 0 error(s) across 43 file(s)`, acceptance checks (`FIXTURE`, `COUNTS`, `GUARD`, `EXCLUDE`, `LOCATE`, `ISSUELESS`, `ROSTER`, `CARRY`, `CONTROL`, `LEGACY-CONTROL`, `LEGACY-LISTED-CLEAN`, `TREEREV`, `PLAYBOOK`, `REPIN`) ok.
- `node tools/policy/agreement.mjs --only discovery` at `8d9d54d232`: `discovery: 859 governance code files, 2977 distinct grammars, 37 shared by two or more files`, `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` at `8d9d54d232`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 3d7b9f6f88b3 (a data-file read is not seen)`.

## Red checks

- `DIRTY` merge with `origin/main` (`3d7b9f6f88b3` `#4240`) in `tests/replay.py`: resolved at `8d9d54d232` by unioning `#4240`'s `COST_BUDGETS` (`cpu_ratio: 1064.6876` and 6-line doc comment) and fifth `COST_CUTS` entry (`b392e366cd`, `from: "2026-12-12T17:30:00Z"`, `factor: 1.3273`) under `#4287`'s `install-away.json` rename; verified by reconstructing `HEAD^1` (`665b2d549769`), `HEAD^2` (`3d7b9f6f88b3`), and `HEAD` (`8d9d54d232`) around `tests/replay.py:533-543,657-668` and confirming clean auto-merges in `tests/closures.json` (`LEDGER-MERGE`) and `tests/features.py`, empty `git grep -n "owner-2026-10-30" HEAD`, zero diff in `tests/structure_budgets.json` against `3d7b9f6f88b3`, and byte-identical claim files against `origin/main`.
- `tests / nightly-status`: `FAILURE` on `665b2d549769` (non-required main-state reporter; `#4287` does not touch `REPORTER_INPUTS`).
- `tests / fast (3.14, 3/4)` (and `gate`, which failed solely on it at `dd8ba16e34`): failed in `tests/doc_claims.py` on `comment ratchet` (`long units 2262 -> 2264`: `custom_components/heatpump_optimizer/open_meteo.py` `3 -> 4` and `tests/replay.py` `21 -> 22`). Cheaper detector: `python3 tests/comment_ratchet.py` (about 25s) or `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`; repaired by splitting both docstring sentences to `<= 40` words (`open_meteo.py` `3 -> 3`, `tests/replay.py` `21 -> 21`, verified at `9dd74c5d16` and `8d9d54d232`: `ALL 473 checks PASSED`).
- `DIRTY` merge with `origin/main` (through `v10.4.7` `e44d291e34`): resolved at `9dd74c5d16` with `claimnotes` installed (`python3 tests/env_drift.py --install-merge-driver`), union-merging `dev/programme/rosters/wave-r10-groups.json` and `dev/programme/rosters/wave-r11-groups.json` (preserving `origin/main` newer `resume` stages/SHAs and issues while keeping `#4287` placeholder renames intact) and `tests/open_meteo.py` (preserving `origin/main` `#4286` `_point_client` test alongside `PLACE_LAT`/`PLACE_LON` client construction); `VERSION`, `manifest.json`, and both claim files (`tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`) match `origin/main`.
- `replay`: `lane wall time within the pull-request replay job's headroom` red locally under load only; expected green on the runner.
- `tools/pr/prepr.sh` at 4b4f674a (Darwin, node 22, Python 3.14): `PRE-PR: 4b4f674a55dc5dbebf0fa3aa7c6e749c42c4caba rc=1`, MODE: FULL; reds: `agreement lane` (repaired at 692acc06: `AGREEMENT ok`, self-test 233 of 233), `carry`/`pr-contract` (this body's Friction line, repaired: `CARRY-AUDIT: 0 unrouted`). Scoped `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` at `8d9d54d232`: `PRE-PR: 8d9d54d2325f1ce9f2f55f4b84af7bbc27a3ea73 00000000000000000 rc=0 elapsed=212s` (`PR-BODY: 0 error(s)`, `FIGURES: 16 resolved, 0 not verified, 0 refused`, `CARRY-AUDIT: 0 unrouted`).
- MODE: FULL: CI runs the full suite and the closures job on this pull request.
- Owed runs, not yet observed at `8d9d54d232`: `node tests/card.mjs`, `node tests/card_drift.mjs origin/main`, `node tests/card_browser.mjs` (picker scenarios use the renamed ids), `tests/features.py` and `tests/entities.py` on Python 3.13+, `tests/harness_headers.py` on CI Python, and full `tests/replay.py`.
- `closures`: `tests/closures.json` and `tests/case_closures.json` carry the fixture rename by path; a Linux re-derivation or the UNDER-SCOPED autofix confirms them.

## Forward-carry

none

## Friction

- n/a: renaming a measured file selects `MODE: FULL` until the closures are re-derived on Linux, which is `gate-scoping.md`'s stated behaviour for a rename; keeping the old path in the closures would keep the old name in the tree. Nothing to carry.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


