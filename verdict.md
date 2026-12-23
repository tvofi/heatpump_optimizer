Fix review: merge d9816a94a5bb599e1e5cc377222f97753703ad53

pending-ci: gate

Delta review of 6a84ab4c086b27b247b1b349f9a4fa874d9abb3e..d9816a94a5bb599e1e5cc377222f97753703ad53, on top of the merge verdict at 6a84ab4c (`probe/pre-4888-6a84ab4c-local2`), whose content is carried.

## The delta

One commit, one line of one comment in `tests/harness_headers.py`: a semicolon becomes a full stop and a capital. Measured by this reviewer (`ev/delta.txt`):

- `tests/comment_ratchet.py` against its merge base: refused at 6a84ab4c, 2251 sentences over 40 words against 2250; passes at this head, 2250. The merge verdict at 6a84ab4c had missed this red.
- The file's syntax tree, docstrings included, is identical at both heads, so no check changes.
- `fold_ledger.py check` prints 0 violations. Main 219b6b722fb1 merges without conflict.
- GitHub's checks at this head: none has concluded red; two are pending.

## Combined cloud test, a19c1343a92f (tree 1df804a14ead)

The tree holds 6a84ab4c, not this head; the difference is that comment line.

| part | commit | result |
|---|---|---|
| a | 5193ff5d | PASS: shard 1, `tests/stress.py` 136 checks, `structure.py`, `policy_lint`, `brief_lint`, `no-copies` |
| b | 7436fada | PASS: shard 2, `tests/entities.py`, rc 0 |
| c | 922c4f1a | PASS: shard 3, `tests/features.py`, rc 0 |
| d | 38978043 | PASS: shard 4, 10 scripts |
| h | 6a8bdca4 | PASS: shard 6, 18 scripts |
| g | 110f02af | **FAIL**: shard 5, one check of `tests/doc_claims.py`, the comment ratchet, on a sentence #4888 added to `tests/harness_headers.py`; the other 14 scripts pass. `tests/doc_claims.py` passes on the base |
| docclaims | 37b742fa | PASS: `tests/doc_claims.py`, all 478 checks, on a19c1343 plus #4888's one-line repair (its head d9816a94) |
| e, f, i | none yet | not published when this was written |

Part b's own notes say its log also holds FAIL lines and 14 tracebacks (`'FakeCoordinator' object has no attribute 'entry'`) that its seat did not classify; the script exited 0. As classified since by another review seat: `tests/entities.py` prints the same tracebacks on main, because its fake coordinator has no `entry` while a real one always has; the FAIL lines are the planted bad inputs of `nightly_ha.py`. Why there are 14 here and 16 on main is not explained. This reviewer did not re-run it; no pull request of this wave changes production code, `tests/harness.py` or the stubs.

## Findings

- Note: split-literal: the repair splits one exemption key; a later one of that shape turns the check red again. Carry: dismissed: it fails loudly, with the remedy beside the table
- Note: contract-scan-gap: thread pins set after a numeric import pass when that import sits in a module-level `try:` or goes through `importlib`. Carry: R12-GOV-scan-coverage
