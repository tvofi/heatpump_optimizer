done

Not done: none.

Base: 74b85c5292a3d18e67468c6443d2d9a08a99917f
Head: d54587cec616b24a1ecda25ff771b26b8f748616 (refs/heads/handoff-wip/r13-nzone-room-law-typed, 1 commit on top)
Diff: 3 files changed, 11 insertions(+), 9 deletions(-) (no cast, no ignore, no Any, no behaviour change)

Checks:
- base_typing (tests/typing_ruler.py --mypy): rc=1 (3 of 12 FAILED; 4 errors: room_law 2, room_alloc 1, solve_gate 1; call-overload 1, no-any-return 3) [logs/base_typing.log]
- mypy_detail (mypy --strict): rc=1 (solve_gate.py:523, room_law.py:71, room_law.py:80, room_alloc.py:119) [logs/mypy_detail.log]
- head_typing (tests/typing_ruler.py --mypy): rc=0 (ALL 10 typing-ruler checks PASSED, 26s) [logs/head_typing.log]
- head_features_plan (tests/features_plan.py): rc=0 (ALL 769 FEATURE CHECKS (PLAN SEAM) PASSED, 931s) [logs/head_features_plan.log]
- head_features_model (tests/features_model.py): rc=0 (ALL 1253 FEATURE CHECKS (MODEL SEAM) PASSED, 280s) [logs/head_features_model.log]
- head_structure (tests/structure.py): rc=0 (STRUCTURE RATCHET PASSED, 39s) [logs/head_structure.log]
- head_entities (tests/entities.py, env -u PYTHONDONTWRITEBYTECODE): rc=0 (ALL 3530 ENTITY CHECKS PASSED, 783s) [logs/head_entities.log]
- base_golden / head_golden (tests/env_drift.py --capture ... --all): rc=0 / rc=0 (77s / 57s) [logs/base_golden.log, logs/head_golden.log]
- head_golden_cmp (byte-compare base vs head): rc=0 (bytes_equal=True, 1720471 bytes, total=57 plan=50 coord=6 config_flow=1 diffs=0) [logs/head_golden_cmp.log]
