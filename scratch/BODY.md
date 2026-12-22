Wires diff-scoped `class_ratchet` evaluation into `tools/pr/ci_predict.py` and `tools/audit/seat/review_packet.py`, and adds an advisory shadow-pilot top-8 open-production-class digest (`<= 1,200` UTF-8 bytes) to `review_packet.py` packets when the three-dot diff touches `custom_components/`.

R2 fix: Eliminated duplicate regex literal `"[A-Za-z_][A-Za-z0-9_]*"` in `tools/audit/classes/p7_dst_compare.py` cleanly to satisfy base's `agreement.mjs` (`unregistered=0`), avoiding reliance on base registry modifications.

Reuses `eval_class_ratchet` from `tools/pr/ci_predict.py` inside `review_packet.py` so diff-selection and `ratchet.read_key` parsing have one owner. `review_packet.py` stays pure/deterministic in `build()` with zero clock reads, and `class_ratchet_at`/`open_class_digest_at` archive the target `head` when `HEAD != --head`.

## Head

9851249b0f67c7b344bbb252c17517f7225f1489

## Mutation proof

- `PROOF tools/audit/seat/review_packet.py:871 CONST_SWAP: killed by tools/audit/seat/review_packet.py, which the diff changed; green on the head and on an inert edit`
  (`python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff origin/main...HEAD --mutant 'tools/audit/seat/review_packet.py:871 CONST_SWAP' --cmd 'python3 -I tools/audit/seat/review_packet.py --self-test'`, rc 0)
- `PROOF tools/audit/seat/review_packet.py:856 RETURN_DEL: killed by tools/audit/seat/review_packet.py, which the diff changed; green on the head and on an inert edit`
  (`python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff origin/main...HEAD --mutant 'tools/audit/seat/review_packet.py:856 RETURN_DEL' --cmd 'python3 -I tools/audit/seat/review_packet.py --self-test'`, rc 0)

## Null control

- `ci_predict.py` `class-ratchet` null control 1 (non-production diff `docs/note.md` with a planted seam in base `coordinator.py`): skips enumerators, `rc=0`, `preds=[]`, `notes=[]`.
- `ci_predict.py` `class-ratchet` null control 2 (clean production diff): runs selected classes (`N-dropped-refresh`, `N-finally-return`), `rc=0`, `preds=[]`, `notes=[]`.
- `review_packet.py` `handoff()` null control 1 (non-production diff `docs/note.md` with a planted seam in base `coordinator.py`): `rc=0`, no `class-ratchet` refusal or advisory, `summary=[]`, `open_class_digest=""`.
- `review_packet.py` `handoff()` null control 2 (clean production diff): `rc=0`, no refusal, `summary=["ok N-dropped-refresh: open=0 (recorded 0)"]`, `open_class_digest` emitted with `advisory shadow-pilot` prefix and `<= 1200` UTF-8 bytes.

## Figures

- `review_packet.py --self-test` (`python3 -I tools/audit/seat/review_packet.py --self-test`): `161 checks, 0 failed` (rc 0)
- `ci_predict.py --self-test` (`python3 -I tools/pr/ci_predict.py --self-test`): `0 failed` (rc 0)
- `p7_dst_compare.py --null` (`python3 -I tools/audit/classes/p7_dst_compare.py --null`): `RESULT comparisons_checked=3 seams=0` (rc 0)
- `agreement.mjs` (`python3 -I tools/policy/agreement_py.py --run && node tools/policy/agreement.mjs --py-json <(python3 -I tools/policy/agreement_py.py --out /dev/stdout)`): `unregistered=0` (rc 0)
- `ref_privacy.py --check` (`python3 -I tools/audit/seat/ref_privacy.py --check`): `0 refused` (rc 0)

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
