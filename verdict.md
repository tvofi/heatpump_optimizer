Fix review: merge 19889418b74263b871034e922b1dbd77d62ee308
pending-ci: gate

Head 19889418b74263b871034e922b1dbd77d62ee308, body c101477b4e6236d658f21944f78229e1983fb647 (names that head). Round 2, a delta review: only `git diff e5f88abab7 19889418b7` was reviewed, two files (`tools/audit/seat/closeout.py`, `dev/programme/HANDOVER.md`).

## The earlier finding: resolved

`step_in_main` now asks `state_doc_paths()`, which gives the living folder and the round's archive for any round number and names no round. `HANDOVER.md` points at `dev/archive/rounds/round10/state/`.

`step_in_main` called on the real trees, with `brief_lint` stubbed to pass and no doomed refs (this reviewer's probe, the same method as round 1):

| Roster | Before the move (7c9b851d86) | At e5f88abab7 (round 1's figures) | This head |
|---|---|---|---|
| wave-r11 | 0 problems | 4 | 0 |
| wave-r10 | 0 | 4 | 0 |
| wave-r9 | 1 (`FLOW-BOARD.md` never landed) | 4 | the same 1 |
| wave-r12 (null: nothing in the tree) | 5 | not measured | 5 |

Mutants of the repair, each through `closeout.py --self-test` (58 checks, 0 failed at the head):

| Mutant | Result |
|---|---|
| archive location dropped | 1 failed: `state docs in the round's archive pass step 1` |
| living location dropped | 8 failed |
| `all` made `any` (both places required) | 9 failed, the archive arm among them |

The existing arm for a document missing from both places still blocks step 1. No special case: one function, one rule for every round.

## Notes

1. Note: reader-left: `plan_phases.discover` still looks only in `dev/programme/round<N>/phases.json`, and the move took round 11's file to the archive. For round 11 it returned the file before the move and returns None now; rounds 9, 10 and 12 return None on both. Its one production caller, `plan_page.py`, then leaves the phases section out without a message. It does not block: the lookup is documented as the running round's file, round 11 is over, `closeout.py` does not draw the page, and `--phases FILE` still draws it. A later redraw of round 11's page through `state_docs.py`, which passes no `--phases`, would lose that section. Round 1 did not name this reader. The body should.
   Carry: R12-CLOSEOUT-CLEANUP
2. Note: layout: round 1's note stands: `tests/layout.json` holds no category for a future `dev/programme/round12/state/`, which `closeout.py` accepts.
   Carry: R12-CLOSEOUT-CLEANUP

## What was run

- Pass at the head: `closeout.py --self-test`, `layout.py`, `structure.py`, `check-wave-script.mjs` (329), `case_select.py --self-test` (89), `brief_lint.mjs`, `policy_lint.mjs`, and the body lint with 0 errors.
- Live references to the two deleted tools: none outside records.
- `git merge-tree` against `origin/main` 5b44b10d95: no conflict; `tests/closures.json` is resolved by its own merge driver. The base, #4924, has merged.
- Combination matrix and plant comparison: no row applies. The branch changes nothing under `custom_components/`, no golden or claim file, no budget, not `VERSION` or `RELEASE_NOTES.md`.
- No rule, gate, threshold or constant is added to the product.
- `env_drift.py --all`: no unclaimed drift and no stale fixture, 57 scenarios.

Not run or not read here: `tests/entities.py` as a whole and the gate (left to CI); the red history of the range (the box's lint leaves it unchecked); `carry_audit.py`, since this handoff came with no review packet; the architecture score.

RESULT: merge; the earlier finding is resolved, two notes carried.

Line 1 lengthened to the full commit id from 61ad24d1, by another reviewer who did not repeat the review; nothing else changed.
