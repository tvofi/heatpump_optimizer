# RCA: recurring friction `absorb-verify` (a verdict class)

Date: 2026-12-25. Key: the block class a reviewer returns when `selftest_absorb.py verify` does not print
`SELFTEST-ABSORB VERIFIED` (`fix-review.md`, the standing absorb pull request). Round 11 counted it at 4 pull
requests and 5 entries (`r11-friction-families/stats-A.txt`); `v10.4.22..771c3df737` adds 2 and 2.
Evidence: `dev/audit/rca/r12-friction-keys/absorb-verify.txt`, and the seven verdict bodies it names.

## 1. The seven blocks

| cause | blocks |
|---|---|
| The reviewer's cloud seat could not download the artifact: its proxy refused the storage host with 403 | #4048, #4065, #4234 (first), #4869 |
| The head was a hand-made merge of `main` on the job's own ref, so its diff was not the table alone | #4214, #4234 (second), #4800 |

None of the seven found a fault in the table. All six pull requests merged.

## 2. Cause

**The review is done twice, and the second reader cannot do it.** Since 2026-11-29 the `selftest-absorb`
workflow (`land` in `selftest_absorb.py`) runs the same `verify` on a runner that reaches the artifacts, and the
approver App reviews the head it passes. The dispatcher sends a reviewer to the pull request all the same:

- #4048: the App approved at 13:58:30Z and the pull request merged at 13:58:33Z. The block was posted at 13:58:35Z.
- #4869: the App had approved at 06:49:32Z. The reviewer was dispatched at 09:55:38Z and blocked at 10:48:00Z.

Two things made the blocks harder to read:

- `absorb` ignores the exit status of `gh run download` and reports any failure as `no selftest-closures artifact
  in run(s) ...`. The four seats each had to list the artifacts to learn that they exist.
- `verify` reads `<head>^..<head>`, so a merge of `main` onto the standing ref can never pass. The remedy is the
  job's next re-cut, not a merge.

## 3. Process state

The four network blocks: **(d)**. `verify` was sound where it was written; the review moved to seats without that
network. The three merge blocks: **(c)**. The usual cure for a stale head was applied to a ref whose one writer
re-cuts it.

## 4. Cost test

Block to the next `merge` verdict or, where none came, to the merge: #4065 85 min, #4214 75 min, #4234 36.3 h
(two blocks), #4800 22 min, #4869 278 min (its `gate` was also red). #4048 lost nothing. Not every minute is this
key's, so the sum is an upper bound. Sending no reviewer costs nothing and saves the review itself.

## 5. Countermeasure

**Proposed, not built here:** delete the second review. `bus.sh dispatch` sends no reviewer to a head on
`handoff/selftest-absorb` whose diff is the table alone, and the clause in `fix-review.md` goes with it. The
clause is policy, so tvofi decides. If the review stays, `absorb` must name a refused download as that.
