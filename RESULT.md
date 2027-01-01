Fix done: 24e4a25e47d20451584926388d61cd1aa600a82b

Code: `handoff-wip/r13-docs-change-first`, one commit on main 371bff4f1b. `BODY.md` and `TITLE.txt` are beside this file. No pull request and no comment were made.

## What was built

1. `fix-review.md` step 19, in the words the change-first readers were given; `fixer.md` step 6 says the fixer does the same reading first. No cap was raised.
2. `bus.sh push-verdict` refuses a `merge` or `blocked` verdict without a well-formed `Docs:` line where one is owed.
3. `review_packet.py` decides whether it is owed (`docs-line`) and prints the same answer in the packet, with the changed constants and labels as a start. Both instrument pages say so.
4. A nonce minted before the merge posts without the line: `dispatch` notes new nonces in `docs-nonces`, and an unnoted one is exempt.
5. `dev/audit/README.md`'s closure step carries the blind replay and its withdrawal rule.
6. `tools/ci/selftest_closures.json` was re-recorded for the three steps `selftest_scope.py precheck` traced.

## Checks at the head

| check | result |
|---|---|
| `prepr.sh` scoped, with `BODY.md` | rc 0; its log says the code steps were skipped |
| `bus.sh --self-test` | 344 checks, 0 failed; main's production code under the first version of these tests: 21 of 343 failed |
| `review_packet.py --self-test` | 175 checks, 0 failed |
| `cloud_relay.sh --self-test` | 601 checks, 0 failed |
| `cloud_dispatch.py --self-test` | passes |
| `tool/mutants.py` | 13 mutants, all red; no mutant, green (`mutants.txt`, where one survivor is the test added afterwards: `mutant_late.txt`) |
| `policy_lint`, `check-wave-script`, `brief_lint`, `rules_sync --check`, `structure.py`, `comment_ratchet.py`, `closure.py no-copies`, `selftest_scope.py static` | rc 0 |
| `field_coverage.mjs` | rc 0 on the working version before the last test and the fixer clause; a second run at the head was cut off by my own 200 s limit |
| `tests/doc_claims.py` | 493 checks, all passed |
| `r9_rc_bus_fetchhead.sh` | rc 2 here and on unchanged main alike: its planted verdicts carry no `bus-nonce:` line, which main already refuses. It tells nothing about this change |

The body lint did not read the red history here; that is left to the check before the merge.

## Merging with `handoff-wip/r13-gate-1b`

`git merge-tree --write-tree` exits 0: no conflict. Both add to `fix-review.md`; the merged file is 140 lines of a 140-line cap, so a further line there by either side needs a cut.

## How often the line is owed

Over the last 200 merges of main (`tool/replay.py`, rows in `replay.txt`): 139 touch files in the two folders, 137 owe the line, 72 of them for the product. Two were free. So in practice nearly every merge that touches these folders owes it; the study counted 164 and 77 with its own rule, which also read code outside these folders.

## For the seat that opens the pull request

- `BODY.md` ticks the contribution licence box, because the body check refuses an unticked one. All of the change was written here and holds no third-party work; whoever opens the pull request makes that statement.
- A cloud reviewer's verdict without the line is refused after its session has ended. The body says why it is not exempt.
- `bus.sh`'s FETCH_HEAD self-test now plants its fetch after the gate's own, which writes no FETCH_HEAD.
- The `contract` class word is used for the block, so no new class was added.
