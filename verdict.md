Fix review: blocked d9816a94a5bb599e1e5cc377222f97753703ad53 harness: the new contract scan turns prepr.sh's self-test red, and with it the instrument-self-tests job

pending-ci: gate

Replaces this reviewer's merge verdict at the same head (b3e88e81), which was given before parts e and i of the combined test were published.

## Block

1. **`prepr.sh --self-test` fails at this head and passes on main.** The combined test (e3f0393a) reads 627 passed and 1 failed on a tree with this pull request, 628 passed on the base. The failing check is the null control of `inline_walk_line` (`tools/pr/prepr.sh:3923`).

   Cause: that check copies `tests/harness_headers.py` and three harnesses into an otherwise empty tree and runs `inline_scan()` there. This pull request makes `inline_scan()` also run `contract_scan()` with the whole `LEGACY_CONTRACT_EXEMPT` table, so every exempted file absent from the small tree reads as a stale exemption, and the scan fails.

   Reproduced by this reviewer (`ev/inline_walk.txt`), the same small tree and the same call:

   | `harness_headers.py` from | small tree | whole tree |
   |---|---|---|
   | main d92805c8 | rc 0 | rc 0 |
   | this head | rc 1, `stale exemption (file missing)` | rc 0 |

   The next check, the drifted-copy refusal, now also passes for the wrong reason at its return code: the scan fails in that tree with or without the drift. Only the check that names the drifted file still tells the two apart.

   The repair is the author's choice. Either the null control must hold a tree the scan can pass, or the contract scan must not run in `inline_walk_line`'s walk. Dropping the stale-exemption refusal on the real tree would lose what it is for. Carry: #4888

## What stands from the merge verdict

- The comment-line repair 6a84ab4c..d9816a94: `tests/comment_ratchet.py` passes, the syntax tree is unchanged.
- Everything the earlier delta review checked at 6a84ab4c, except as above.

## Not run

- `prepr.sh --self-test` as a whole, `tests/entities.py` and the closures job (part f, running): not run by this reviewer. pending-ci: gate
