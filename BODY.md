Where building a batch of reviewed heads takes no judgement, a tracked tool now does it (group R12-OWNER-BATCH-BUILDER): `tools/audit/seat/batch_build.py`.

- `plan` takes every head whose item's newest verdict is a merge and that is neither in the base nor in another batch, tries the merges in memory with `git merge-tree` and this repository's merge drivers, and prints the largest set that joins without a conflict. Each head left out names the file and the member it collides with, or what it waits for.
- `build` makes one merge commit per member, with its head and verdict in the message. It stops at the first conflict, prints both sides' hunks and verdicts, resolves nothing, and goes on after the seat's commit. What is done is read from ancestry; there is no state file.
- `check` makes every merge of the joined head again by machine and compares. A merge that comes out the same is `MECHANICAL`. Everything a person wrote, also inside a clean merge, is `REVIEWED by <ref>` or `NEEDS-REVIEW`. A commit that stands on a member is cleared only by the verdict on the join, whose item the caller names with `--join`; `UNLISTED` names a reviewed head that is neither a member nor the join. It also prints the budget rows several members moved, the ledger rows, the scripts by box, the box plan with one real start of Home Assistant, and the body's member table.

No rule is copied: the verdict grammar is `proof_watch.parse_verdict`, the stages and edges are `roster_lib`'s, the scripts `tests/closure.py select`'s, the boxes `tools/ci/shards.py`'s. The box script's required steps are read from its own table (`--whole FILE`), because that script is not in the tree.

Two inputs of the brief are not used. `batch_tree_check.py` (5ca0af74) is on no ref of origin, and the tools batch has no published body. The join checks `check` lists come from the repairs in the batches' histories instead. If the file turns up, its rules have to be held against this tool.

What to know when using it:

- The largest set is exact for collisions with the base, between two heads, and for those three or more heads make together, where the whole set is merged before it is printed. For the last kind the members named are those that touch the file.
- A head marked `no roster group found` may belong to a closed pull request. The tool says so and does not decide.
- A lane that was cut from the batch itself carries the batch's merges. Its verdict does not cover them, listed as a member or not, and `check` lists them. History cannot tell such a lane from the joined head, and a name cannot either (`card-batch` is a lane, `batch-b` a join), so without `--join` nothing that stands on a member is cleared.
- `plan` prints the roster it read. Without `--roster-ref` it refuses an older round's roster (origin holds the next round's roster branch) and one in which no candidate has a group.

## Answer to the review of a0696d34

- Blocking 1, `check` cleared unreviewed hand resolutions: fixed as above. In the same place a commit on an older commit of a member was cleared too (`e8f3eaaaa924` in batch B); it is held now.
- Blocking 2, `plan` read the older round's roster: fixed as above.
- Note superseded-head: `plan` leaves out a head whose group records a newer head over it, or another head judged later. A recorded head that is only different, or cannot be read, is a note on the member. A part is held against its own part only.
- Note batch-name: an item's own branch is a batch only when it holds another item's reviewed head.
- Note largest-set: the set is chosen by the heads it brings in.
- Note stale-body: the commands below carry `--main <base>`, and `check` exits 2 with that advice when main holds the head.
- Note job-list was dismissed by the reviewer; nothing changed. The reviewer's sixth note asked for nothing.

## Head

`3bd8e73bb397f716423b4897add627b6a36260e9`, with main `381da76e7e8f303993c2fafa6b79775b8ae1e422` (v11.1.1, the tip at 2026-12-25T15:49Z) merged in, because the first round's budget row met main's own. It continues `a0696d341ccd6dae9575012a23a762b24d7eeb49`. The replays were taken at `batch_build.py`'s last change; the commits after it change only its self-test, and the merge touches neither. The self-test, `structure.py`, `doc_claims.py`, `entities.py` and the live plan were run again on the merged tree.

## Mutation proof

`mutant_run.py --probe --diff origin/main...HEAD --mutant '<line>' --cmd 'python3 -I tools/audit/seat/batch_build.py --self-test'`:

- `PROOF tools/audit/seat/batch_build.py:698 GUARD_OFF: killed` (blocking 1: what stands on a member's commit is the join)
- `PROOF tools/audit/seat/batch_build.py:804 GUARD_OFF: killed` (blocking 2: an older round's roster refuses)
- `PROOF tools/audit/seat/batch_build.py:817 GUARD_OFF: killed` (blocking 2: a roster that knows no candidate refuses)
- `PROOF tools/audit/seat/batch_build.py:240 GUARD_OFF: killed` (a blocked head is no member)
- `PROOF tools/audit/seat/batch_build.py:533 GUARD_OFF: killed` (`build` refuses an unreviewed member)
- `PROOF tools/audit/seat/batch_build.py:549 GUARD_OFF: killed` (`build` stops at a conflict)
- `PROOF tools/audit/seat/batch_build.py:722 GUARD_OFF: killed` (`check` refuses a member that is not in the head)
- `PROOF tools/audit/seat/batch_build.py:736 GUARD_OFF: killed` (`check` refuses committed conflict markers)

This round's diff to `batch_build.py` (a0696d34...HEAD) draws 94 mutants, each probed alone: 91 killed, 3 survive, see Unpinned sites. Twelve more were made by hand on the new conditions, one part of a condition each: 12 killed, two of them by checks added for it. The 489 mutants of the first round were not run again.

## Null control

- One member alone, in the self-test: that member is the batch, nobody is left out.
- Blocking 1: a reviewed head that stands on no member still clears its own commits, and so does an item's own next round. With `--join` naming the verdict on the join, everything under it is cleared.
- Blocking 2: a roster that knows a candidate is read without the option; a named one is always read, and a `NOTE` says when it knows none.
- In the self-test each refusal stands beside the case that passes.

## Figures

The reviewer's case, batch B at `e7e0fafda0ed` with the verdicts as they stood before the joined head was reviewed (`check --base 324ee832 --main 324ee832 --head e7e0fafda0ed --member <head>...`, the listing without the `pre-batch-b` refs):

| scope-relief | a0696d34 (the reviewer's run) | this head |
|---|---|---|
| not listed | 13 `REVIEWED` | 0 `REVIEWED`, 13 `NEEDS-REVIEW`, one `UNLISTED scope-relief` |
| listed | 12 `NEEDS-REVIEW` | 12 `NEEDS-REVIEW` |

`plan` on the live refs: without `--roster-ref` it exits 1 and names `origin/handoff/audit-r12-roster`; with it 9 members, 51 left (13 and 45 before v11.1.1 and the verdicts of the last hour).

Replays, each `plan --roster-ref origin/handoff/audit-r12-roster --base <base> --member <head>...` and `check --base <base> --main <base> --head <head> --join <item> --member <head>...` on the member table of the batch's body (for tools, on the merges in its history):

| batch | base, head | `--join` | joins without a hand | left out | needs review |
|---|---|---|---|---|---|
| B | 324ee832, 4623d0ed | batch-b | 8 of 8 | 0 | 0 |
| C | 4623d0ed, 18316ac1 | batch-c | 3 of 9 | 6 | 0 |
| D1 | 88b4b398, 2a8916ad | batch-d1 | 5 of 10 | 5 | 2 |
| tools | 2d960d09, 99585f95 | batch-c, which it holds | 5 of 7 | 2 | 6 |

- Every member of the four tables is in its head, and `check` exits 0 on each.
- D1's two are `d4a8445a` and `2a8916ad`, committed after its last merge verdict. The tools batch has no verdict on a joined head: its five hand-made commits are open, and `bfaf0b2e`, #4862's reviewed head, which stands on a member's older commit and is not listed. Before this round that one read as reviewed.
- `python3 -I tools/audit/seat/batch_build.py --self-test`: `batch_build self-test: 141 checks, 0 failed`. The new checks were written first: on the old tool 13 of them failed and the unknown `--join` ended the run.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No budget row differs from main's: v11.1.1 recorded the one the first round had taken. `python3 tests/doc_claims.py`: `ALL 487 checks PASSED`. `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3356 ENTITY CHECKS PASSED`.
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: 0 unwired, 0 index gaps. `python3 tools/audit/check_scopes.py --repo .`: every seat ok. `node tools/policy/policy_lint.mjs`: 0 errors.
- The gate reads `MODE: FULL`, because `tools/ci/selftest_closures.json` is a gate file; the rest of the suite is left to CI. No job of the box plan was run here, the start of Home Assistant included. The red history was not read here.

## Unpinned sites

Three mutants of this round's lines survive, each with the same result as the line it replaces:

- `rsplit("/", 1)` as `rsplit("/", 2)`: the last part is the same.
- `v.sha in old` back to the ancestry call: the set is that history, read once.
- `range(len(order) + 1)` as `+ 2`: one more empty entry nothing reads.

From the first round seven survive: `sys.path[:0]` as `[:1]`, `WORKERS` as 5, the two offsets of the batch read by one, `needs[m] <= now` as `<`, and the two lines of the script's own entry, where the CI step's tally line refuses a script that runs nothing.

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
