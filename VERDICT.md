Fix review: merge 49134d9ef69d365c8ce0cfa81cf5316574df1843

bus-nonce: b175b14f8f056c7145210f3a2e4ac106
pending-ci: gate

Carries the merge verdict at this same head, `probe/pre-4890-49134d9e-local3` (round 2, delta over ec43ace2, which was blocked). This reviewer read it and re-measured only what is listed here; its evidence stays on that ref.

## Checked by this reviewer

- The head is live on the pull request and is the one the earlier verdict names.
- It is one of the seven heads in the combined tree a19c1343a92f (#4888 has since moved by one comment line), and merges with main 219b6b722fb1 without a manual resolution.
- GitHub's concluded reds: No check has concluded red. All that ran were cancelled or skipped.

## Combined cloud test, a19c1343a92f (tree 1df804a14ead)

| part | commit | result |
|---|---|---|
| a | 5193ff5d | PASS: shard 1, `tests/stress.py` 136 checks, `structure.py`, `policy_lint`, `brief_lint`, `no-copies` |
| b | 7436fada | PASS: shard 2, `tests/entities.py`, rc 0 |
| c | 922c4f1a | PASS: shard 3, `tests/features.py`, rc 0 |
| d | 38978043 | PASS: shard 4, 10 scripts |
| h | 6a8bdca4 | PASS: shard 6, 18 scripts |
| g | 110f02af | **FAIL**: shard 5, one check of `tests/doc_claims.py`, the comment ratchet, on a sentence #4888 added to `tests/harness_headers.py`; the other 14 scripts pass. `tests/doc_claims.py` passes on the base |
| docclaims | 37b742fa | PASS: `tests/doc_claims.py`, all 478 checks, on a19c1343 plus #4888's one-line repair (its head d9816a94) |
| e and i | e3f0393a | **FAIL**, neither red is this pull request's: 133 of 135 instrument self-tests pass. `ci-predictor` fails the same 4 checks on the base e62f56bb. `prepr` fails one, the null control of `inline_walk_line`, which is #4888's |

The `prepr` red is #4888's, and this reviewer checked that: `tests/harness_headers.py` in the combined tree is the same blob as at #4888's 6a84ab4c, while this head holds main's blob. The scan passes on main's file and fails on #4888's. The part's own record says the opposite, that the file came from one of the other six; it took main's blob for a new one.

Part b's own notes say its log also holds FAIL lines and 14 tracebacks (`'FakeCoordinator' object has no attribute 'entry'`) that its seat did not classify; the script exited 0. As classified since by another review seat: `tests/entities.py` prints the same tracebacks on main, because its fake coordinator has no `entry` while a real one always has; the FAIL lines are the planted bad inputs of `nightly_ha.py`. Why there are 14 here and 16 on main is not explained. This reviewer did not re-run it; no pull request of this wave changes production code, `tests/harness.py` or the stubs.

## Closures

closures: not measured at the batch, part f running. The diff edits `tests/entities.py` and `tools/release/stamp.py` and three workflows. The checks it moves or adds in `tests/entities.py` read `codeql.yml`, `pages.yml` and `release.yml`, all already in that script's recorded closure; no import is added, and the only new file is the delivery row, which no gate script's closure holds.

## Findings

- Note: first-live-run: the ZIP attestation and the bundle upload can only be proved by the next real release: read back both assets on it and run `gh attestation verify` on the ZIP. Carry: #4610
