Fix review: merge c70ca3d1a86c3574d892fdb2dd3f652eb201c524

bus-nonce: 41709b0c50b04a1eba254834342a65cc
pending-ci: gate

Carried from 258951c6 (`probe/pre-4880-258951c6-local`) to this head. Two merges lie between: 8f274881 takes 258951c6 in, and c70ca3d1 merges main d46b45d3. Neither has a hand-resolved hunk, and all 33 files of the pull request carry the same changed lines before and after. No test was run at c70ca3d1; in the text below, "this head" means 258951c6.

Round 3, a delta review of 99608e5265da..258951c6edf5: one merge of main 9e8d9ab5 (v11.0.6). The verdict at 99608e52 (`probe/pre-4880-99608e52`, another review seat's) blocked on one thing, a conflict with main in `tests/features_actuation.py`, and found no defect in the change itself.

## The block is resolved

- The merge keeps both sections whole: this branch's "R12-SEAM-climate-state" and main's "#4481". Against git's own merge it differs only by the three conflict markers and blank lines.
- `tests/features_actuation.py` at this head: 221 of 221, both sections included (`ev/features-actuation.txt`). This is the count the last verdict got on its own trial merge.
- The pull request's own changed lines are the same in all 33 files, before and after. `module_excess_loc` is recorded at 21458 against main's 21469, as reviewed.
- It merges with main d46b45d3 without a conflict.
- `closure.py no-copies` passes. `VERSION`, the manifest, `RELEASE_NOTES.md`, the golden and the claim files are untouched.

## Not run

- The gate, `tests/entities.py`, `tests/doc_claims.py`, `tests/structure.py` and `env_drift.py --all`. The author reports `env_drift.py --all` exit 0 at this head. The other verdict's readings were taken at 99608e52. pending-ci: gate

## Findings

- Note: root-cause-unanswered: carried from the last verdict, "Red checks" says none while `gate` was red at 722c2052, where the test jobs had been cancelled. Carry: dismissed: cancelled test jobs, not a defect of the change
