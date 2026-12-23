Wires diff-scoped `class_ratchet` evaluation into `tools/pr/ci_predict.py` and `tools/audit/seat/review_packet.py`, and adds an advisory shadow-pilot top-8 open-production-class digest (`<= 1,200` UTF-8 bytes) to `review_packet.py` packets when the three-dot diff touches `custom_components/`.

Reuses `eval_class_ratchet` from `tools/pr/ci_predict.py` inside `review_packet.py` so diff-selection and `ratchet.read_key` parsing have one owner. `review_packet.py` stays pure/deterministic in `build()` with zero clock reads, and `class_ratchet_at`/`open_class_digest_at` archive the target `head` when `HEAD != --head`.

## Head

`e85634f301b7271ae0532f374289c6d52ae985fe` adds two commits to `9e1cd56edd92e8ebc9dbdcdf50b431404ba753f7`: `29f7f12df603` (`tools/pr/ci_predict.py`: class-ratchet round reads are named by a wildcard segment) and the fixture edit in `tools/pr/prepr.sh`.

`9e1cd56edd92e8ebc9dbdcdf50b431404ba753f7` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4830.md`. The authored code head is `b6e34bde0ad50464e3087c262dfa201adfd2acd1`.

`be1e6d036f8dfea6e3a918b3202685596d443efc` merges origin/main `d7de0b05fb` into the authored code head `b6e34bde0ad50464e3087c262dfa201adfd2acd1` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

58336d48e50bbcee237e31bbe6cb0a37fd9217bc

## Mutation proof

- `PROOF tools/audit/seat/review_packet.py:871 CONST_SWAP: killed by tools/audit/seat/review_packet.py, which the diff changed; green on the head and on an inert edit`
  (`python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff origin/main...HEAD --mutant 'tools/audit/seat/review_packet.py:871 CONST_SWAP' --cmd 'python3 -I tools/audit/seat/review_packet.py --self-test'`, rc 0)
- `PROOF tools/audit/seat/review_packet.py:856 RETURN_DEL: killed by tools/audit/seat/review_packet.py, which the diff changed; green on the head and on an inert edit`
  (`python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff origin/main...HEAD --mutant 'tools/audit/seat/review_packet.py:856 RETURN_DEL' --cmd 'python3 -I tools/audit/seat/review_packet.py --self-test'`, rc 0)
- Scratch-copy mutation checks on `tools/pr/ci_predict.py` via `ci_predict.class_ratchet_self_test` (full `mutant_run.py --probe` with `ci_predict.py --self-test` timed out past 600s under 3x baseline):
  - `tools/pr/ci_predict.py:1627 LINE_REVERT`: rc 1 (`FAIL class-ratchet: class-ratchet is in ARMS and not GATED_ARMS`)
  - `predict() diff_all->changed`: rc 1 (`FAIL class-ratchet: pure deletion of a production file is selected by predict() (not dropped by tracked filter)`)
  - `eval_class_ratchet got>rec -> got>rec+1`: rc 3 (failed positive control, `repairs()`, and pure deletion control)
  - `eval_class_ratchet got<rec -> False`: rc 1 (`FAIL class-ratchet: drop control emits advisory note and keeps rc=0`)

## Null control

- `ci_predict.py` `class-ratchet` null control 1 (non-production diff `docs/note.md` with a planted seam in base `coordinator.py`): skips enumerators, `rc=0`, `preds=[]`, `notes=[]`.
- `ci_predict.py` `class-ratchet` null control 2 (clean production diff): runs selected classes (`N-dropped-refresh`, `N-finally-return`), `rc=0`, `preds=[]`, `notes=[]`.
- `ci_predict.py` live check against `a8912b46825f`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)` (`rc=0`).
- `review_packet.py` `handoff()` null control 1 (non-production diff `docs/note.md` with a planted seam in base `coordinator.py`): `rc=0`, no `class-ratchet` refusal or advisory, `summary=[]`, `open_class_digest=""`.
- `review_packet.py` `handoff()` null control 2 (clean production diff): `rc=0`, no refusal, `summary=["ok N-dropped-refresh: open=0 (recorded 0)"]`, `open_class_digest` emitted with `advisory shadow-pilot` prefix and `<= 1200` UTF-8 bytes.
- `review_packet.py` `open_class_digest` non-`custom_components/` diff returns `""` and `build()` omits `advisory shadow-pilot`.
- `tools/audit/archscore/gate.py` over `a8912b46825f..58336d48e50b`: `Architecture score: dS +0.0000 NULL`.

## Figures

- `review_packet.py --self-test` (`python3 -I tools/audit/seat/review_packet.py --self-test`): `161 checks, 0 failed` (rc 0)
- `ci_predict.py --self-test` (`python3 -I tools/pr/ci_predict.py --self-test`): `0 failed` (rc 0)
- `selftest_wiring.py --check` (`python3 -I tools/audit/seat/selftest_wiring.py --check`): `174 self-testing, 174 wired, 0 unwired`, `0 index gap(s)` (rc 0)
- `tests/structure.py` (`python3 tests/structure.py`): `STRUCTURE RATCHET PASSED` (rc 0)
- `tools/audit/archscore/gate.py` (`python3 -I tools/audit/archscore/gate.py --base a8912b46825f7ab650b45c172e1630d8f8c82538 --head 58336d48e50bbcee237e31bbe6cb0a37fd9217bc --body <BODY.md>`): `PASS: dS +0.0000 NULL, no gate metric rose` (rc 0)
- `ref_privacy.py --check` (`python3 -I tools/audit/seat/ref_privacy.py --check`): `0 refused` (rc 0)
- `ci_predict.py` (`PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`): `rc=0`

## Red checks

- `governance / instrument-self-tests` at `9e1cd56edd92`, two steps. Roster library: `tools/pr/ci_predict.py:1461: module constant: round11`, a round literal in a `tools/` default; fixed by `29f7f12df603`, and `roster_lib.py --self-test` prints `135 checks, 0 failed`. Pre-PR self-check: `607 passed, 1 failed` (`an unpinned site warns, never refuses`), the class-ratchet arm running its enumerators on a fixture branch under a `python3` without `voluptuous`; fixed by removing `class_ratchet.json` from that fixture, and `prepr.sh --self-test` prints `608 passed, 0 failed` on a macOS host, which may have `voluptuous`. Cheaper detector: the two self-tests run before the handoff, a few minutes.
- `tests / graders-head-copy` at `9e1cd56edd92`: cancelled at its `timeout-minutes: 10` bound, in the `field_coverage.mjs` step. No finding was printed; no cheaper detector is known.
- `ci_predict.py --self-test` on that macOS host prints `5 failed` (agreement-lane arms) both at this head and at `9e1cd56edd92`, whose CI run passed those arms.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

