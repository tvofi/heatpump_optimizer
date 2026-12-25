Where building a batch of reviewed heads takes no judgement, a tracked tool now does it (group R12-OWNER-BATCH-BUILDER): `tools/audit/seat/batch_build.py`.

- `plan` takes every head whose item's newest verdict is a merge and that is neither in the base nor in another batch, tries the merges in memory with `git merge-tree` and this repository's merge drivers, and prints the largest set that joins without a conflict. Each head left out names the file and the member it collides with, or what it waits for.
- `build` makes one merge commit per member, with its head and verdict in the message. It stops at the first conflict, prints both sides' hunks and verdicts, resolves nothing, and goes on after the seat's commit. What is done is read from ancestry; there is no state file.
- `check` makes every merge of the joined head again by machine and compares. A merge that comes out the same is `MECHANICAL`. Everything a person wrote, also inside a clean merge, is `REVIEWED by <ref>` or `NEEDS-REVIEW`. It also prints the budget rows several members moved, the ledger rows, the scripts by box, the box plan with one real start of Home Assistant, and the body's member table.

No rule is copied: the verdict grammar is `proof_watch.parse_verdict`, the stages and edges are `roster_lib`'s, the scripts `tests/closure.py select`'s, the boxes `tools/ci/shards.py`'s. The box script's required steps are read from its own table (`--whole FILE`), because that script is not in the tree.

Two inputs of the brief are not used. `batch_tree_check.py` (5ca0af74) is on no ref of origin, and the tools batch has no published body. The join checks `check` lists come from the repairs in the batches' histories instead. If the file turns up, its rules have to be held against this tool.

What to know when using it:

- The largest set is exact for collisions with the base, between two heads, and for those three or more heads make together, where the whole set is merged before it is printed. For the last kind the members named are those that touch the file.
- A head marked `no roster group found` may belong to a closed pull request. The tool says so and does not decide.
- A member that was cut from the batch itself carries the batch's merges. Its verdict does not cover them, and `check` lists them.

## Head

`a0696d341ccd6dae9575012a23a762b24d7eeb49`, on main `638ef80fdb1f990188cb8d0341f410251e81b5bf`. Everything below was measured at its parent `d9f9c30c2e8cb832fa8e717f50c9467031283087`; the head adds only one recorded row of `tests/structure_budgets.json`.

## Mutation proof

`mutant_run.py --probe --diff origin/main...HEAD --mutant '<line>' --cmd 'python3 -I tools/audit/seat/batch_build.py --self-test'`:

- `PROOF tools/audit/seat/batch_build.py:234 GUARD_OFF: killed` (a blocked head is no member)
- `PROOF tools/audit/seat/batch_build.py:489 GUARD_OFF: killed` (`build` refuses an unreviewed member)
- `PROOF tools/audit/seat/batch_build.py:505 GUARD_OFF: killed` (`build` stops at a conflict)
- `PROOF tools/audit/seat/batch_build.py:644 GUARD_OFF: killed` (`check` refuses a member that is not in the head)
- `PROOF tools/audit/seat/batch_build.py:659 GUARD_OFF: killed` (`check` refuses committed conflict markers)

All 489 mutants drawn in `batch_build.py` were run: 482 killed, 7 survive, see Unpinned sites. A mutant killed in an earlier round was not run again after checks were added.

## Null control

- One member alone: `batch_build.py plan --base 88b4b39842 --member d95f382e9e3de2686eb40631d891ee41332190d3` prints that member and `PLAN members=1 left=0`.
- Planted: the same plan with `390acbc438a1`, which no verdict names, and with `f756df06684d`, which a verdict blocks, exits 1 with a `REFUSE` line and plans nothing.
- In the self-test each refusal stands beside the case that passes.

## Figures

Replays, each `batch_build.py plan --base <base> --member <head>...` and `batch_build.py check --base <base> --head <head> --member <head>...` on the member table of the batch's body (for tools, on the merges in its history):

| batch | base, head | joins without a hand | left out | merges and commits: mechanical, by hand, repairs | needs review |
|---|---|---|---|---|---|
| B | 324ee832, 4623d0ed | 8 of 8, seven of them inside scope-relief, which was cut from the batch | 0 | 7, 6, 6 | 0 |
| C | 4623d0ed, 18316ac1 | 3 of 9 | 6 | 10, 8, 11 | 0 |
| D1 | 88b4b398, 2a8916ad | 5 of 10 | 5 | 17, 9, 17 | 2 |
| tools | 2d960d09, 99585f95 | 5 of 7 | 2 | 7, 2, 3 | 5 |

- Every member of the four tables is in its head. The files the machine finds in conflict are those the seats resolved; the merges they did not touch come out byte for byte.
- "By hand" for C holds two merges without a conflict that were edited all the same: `f1745e2e` and `65772f93`, both in budget files.
- D1's two are `d4a8445a` and `2a8916ad`, committed after its last merge verdict. The tools batch has no verdict on a joined head yet, so its five hand-made commits are open.
- A real `build` of the tools batch from 2d960d09 (`plan --keep-colliding`, then `build`) stopped twice, at test-barriers and test-gates-f, on the six files the seat had met, and merged the other five. The history's resolutions were used for the two stops.
- `python3 -I tools/audit/seat/batch_build.py --self-test`: `batch_build self-test: 110 checks, 0 failed`.
- Verdict reading, over every verdict, review-probe and pre-review ref on origin: 661 first lines inside the grammar, 1 ref unread and named. One accepted verdict's `ev/HEAD.txt` holds a run log instead of a head, so only evidence that names another head is a fault.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The head records `inherited_excess_loc` 811 to 810. The row is main's: main's own tree, exported without history, reads `gain inherited_excess_loc 810 (budget 811, -1; not yet recorded`, and `review_packet.py handoff` refused this branch for it. `python3 tests/doc_claims.py`: `ALL 487 checks PASSED`. `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3356 ENTITY CHECKS PASSED`.
- `python3 tools/pr/ci_predict.py --base origin/main`: no red predicted. `python3 -I tools/audit/seat/selftest_wiring.py --check`: 0 unwired, 0 index gaps. `python3 tools/audit/check_scopes.py --repo .`: every seat ok.
- The gate reads `MODE: FULL`, because `tools/ci/selftest_closures.json` is a gate file; the rest of the suite is left to CI. No job of the box plan was run here, the start of Home Assistant included.

## Unpinned sites

Seven mutants of `batch_build.py` survive:

- `sys.path[:0]` as `[:1]`, `WORKERS` as 5, and the two offsets of the batch read by one: the result is the same. The offsets drop the first character of an object name nothing reads.
- `needs[m] <= now` as `<`: the head itself is in `now` and never in its own needs, so the two are the same.
- The two lines of the script's own entry: a script that runs nothing exits 0, and the CI step's tally line refuses that.

## Architecture score

n/a: no file under `custom_components/` changes.

## Red checks

none known at this head.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
